import hashlib
import json
from pathlib import Path

import catalog_text
import jsonschema

SCHEMA = json.loads((Path(__file__).resolve().parent.parent / "src/lib/input/catalog.schema.json").read_text(encoding="utf-8"))
ENTRY = jsonschema.Draft202012Validator({"$ref": "#/$defs/entry", "$defs": SCHEMA["$defs"]})
ITEM = jsonschema.Draft202012Validator({"$ref": "#/$defs/item", "$defs": SCHEMA["$defs"]})
SHELL = jsonschema.Draft202012Validator({**SCHEMA, "properties": {**SCHEMA["properties"], "items": {"type": "array"}}})
FEATURES = frozenset()
SHARED = ("id", "lang", "title", "source", "kind", "level", "levelBasis", "credits", "spokenLanguage", "captionLanguages")


class CatalogRejected(ValueError):
    pass


class ItemRejected(ValueError):
    pass


def entry_fits(entry):
    return (ENTRY.is_valid(entry) and len(entry["pageStats"]) == entry["pages"]
            and entry["file"] == f"items/{entry['lang']}/{entry['id']}.{entry['sha256'][:12]}.json"
            and all(s["tokens"] == s["unmapped"] + sum(s["lemmas"].values()) for s in entry["pageStats"]))


def read(raw, last_revision=0, features=FEATURES):
    try:
        catalog = json.loads(raw)
    except ValueError as e:
        raise CatalogRejected("not JSON") from e
    if not isinstance(catalog, dict) or not SHELL.is_valid(catalog) or type(catalog["revision"]) is not int:
        raise CatalogRejected("unknown version or shape")
    if catalog["revision"] < last_revision:
        raise CatalogRejected("older than the last catalog")
    kept, skipped, seen = [], [], set(catalog["withdrawn"])
    for entry in catalog["items"]:
        if entry_fits(entry) and entry["id"] not in seen and set(entry.get("requires", [])) <= features:
            seen.add(entry["id"])
            kept.append(entry)
        else:
            skipped.append(entry.get("id") if isinstance(entry, dict) else None)
    return {**catalog, "items": kept}, skipped


def right_fits(right):
    version = right["license"].removeprefix("CC BY ")
    return (right["licenseUrl"] == f"https://creativecommons.org/licenses/by/{version}/"
            and set(right["licenseChecks"].values()) == {f"BY {version}"})


def all_rights(item):
    for key, value in item["rights"].items():
        if key in ("text", "image", "audio", "video"):
            yield key, value
        elif key in ("translations", "captions"):
            yield from ((key, v) for v in value.values())


def item_fits(entry, item):
    rights, credits = item["rights"], item["credits"]
    main = rights.get("text") or rights.get("video")
    if any(item.get(k) != entry.get(k) for k in SHARED) or not main:
        return False
    if (main["license"], main["humanStatus"]) != (entry["license"], entry["humanStatus"]):
        return False
    if (len(item["pages"]), catalog_text.modes(item)) != (entry["pages"], entry["modes"]):
        return False
    if not set(credits["authors"] + credits["translators"]) <= set(main["people"]):
        return False
    for kind, right in all_rights(item):
        if not right_fits(right) or (kind in ("audio", "video") and right["humanStatus"] != "reviewed"):
            return False
    for number, (page, stats) in enumerate(zip(item["pages"], entry["pageStats"]), 1):
        if page["n"] != number or not page["tokens"] or catalog_text.span_problems("page", page["text"], page["tokens"]) \
                or catalog_text.page_stats(page) != stats:
            return False
        if any(kind in page and kind not in rights for kind in ("image", "audio")) \
                or not set(page.get("translations", {})) <= set(rights.get("translations", {})):
            return False
    return all(kind in rights for key, kind in (("titleImage", "image"), ("titleAudio", "audio"), ("video", "video")) if key in item) \
        and {t["id"] for t in item.get("captions", [])} <= set(rights.get("captions", {}))


def read_item(entry, data):
    if not entry_fits(entry):
        raise ItemRejected("entry is not valid")
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ItemRejected("size or hash")
    try:
        item = json.loads(data)
    except ValueError as e:
        raise ItemRejected("not JSON") from e
    if not ITEM.is_valid(item) or not item_fits(entry, item):
        raise ItemRejected("item does not match its entry or rules")
    return item


def media_opens(ref, data):
    return len(data) == ref["bytes"] and hashlib.sha256(data).hexdigest() == ref["sha256"]

import json
from pathlib import Path

import jsonschema

SCHEMA = json.loads((Path(__file__).resolve().parent.parent / "src/lib/input/catalog.schema.json").read_text(encoding="utf-8"))
ENTRY = jsonschema.Draft202012Validator({"$ref": "#/$defs/entry", "$defs": SCHEMA["$defs"]})
SHELL = jsonschema.Draft202012Validator({**SCHEMA, "properties": {**SCHEMA["properties"], "items": {"type": "array"}}})
FEATURES = frozenset()


class CatalogRejected(ValueError):
    pass


def read(raw, last_revision=0, features=FEATURES):
    try:
        catalog = json.loads(raw)
    except ValueError as e:
        raise CatalogRejected("not JSON") from e
    if not isinstance(catalog, dict) or not SHELL.is_valid(catalog):
        raise CatalogRejected("unknown version or shape")
    if catalog["revision"] < last_revision:
        raise CatalogRejected("older than the last catalog")
    kept, skipped, seen = [], [], set(catalog["withdrawn"])
    for entry in catalog["items"]:
        if ENTRY.is_valid(entry) and entry["id"] not in seen and set(entry.get("requires", [])) <= features:
            seen.add(entry["id"])
            kept.append(entry)
        else:
            skipped.append(entry.get("id") if isinstance(entry, dict) else None)
    return {**catalog, "items": kept}, skipped

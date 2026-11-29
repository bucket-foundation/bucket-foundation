import hashlib
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = json.loads((HERE / "input_provenance.json").read_text())
BLOCKED_VIDEOS = frozenset(RULES["blockedVideos"])
CAPTIONS = frozenset(RULES["captionSha256"])
REVIEWED = {r["id"]: r for r in RULES["reviewed"]}
TATOEBA = frozenset({"tatoeba"})
OPEN = frozenset({"african-storybook", "storyweaver", "global-storybooks", "global-voices", "voa", "voa-learning-english"})
TATOEBA_LICENSE = "CC-BY 2.0 FR"
OPEN_LICENSE = re.compile(r"CC BY \d\.\d|CC0(?: 1\.0)?|Public Domain")
PACKS = {"zh-Hans": "zh"}


class ProvenanceError(ValueError):
    pass


def text_sha(text):
    norm = " ".join(unicodedata.normalize("NFC", text).casefold().split())
    return hashlib.sha256(norm.encode()).hexdigest()


def is_reviewed(item):
    r = REVIEWED.get(item.get("id"))
    return bool(r and r["textSha256"] == text_sha(item.get("text") or "") and r["sentenceIds"] == item["source"].get("sentenceIds"))


def item_problems(item, lang, sources):
    out = []
    src = item.get("source") if isinstance(item.get("source"), dict) else {}
    name = src.get("name")
    if name not in sources:
        out.append(f"source {name!r} is not allowed")
    if item.get("media") or item.get("kind") not in ("sentence", "passage"):
        out.append("media item")
    if item.get("translationSource") not in (None, "human"):
        out.append(f"translationSource {item['translationSource']!r}")
    if not isinstance(item.get("text"), str) or not item["text"].strip():
        out.append("no text")
    for key in ("text", "translation"):
        if isinstance(item.get(key), str) and text_sha(item[key]) in CAPTIONS:
            out.append(f"{key} matches a blocked caption")
    if name == "tatoeba":
        ids = src.get("sentenceIds") or {}
        own = ids.get(PACKS.get(lang, lang))
        if item.get("license") != TATOEBA_LICENSE:
            out.append(f"licence {item.get('license')!r}")
        if not (own and item.get("id") == f"tatoeba:{PACKS.get(lang, lang)}:{own}" or is_reviewed(item)):
            out.append("no sentence id in its own language")
        if item.get("translation") and not ids.get("en"):
            out.append("translation has no sentence id")
    elif not OPEN_LICENSE.fullmatch(str(item.get("license"))):
        out.append(f"licence {item.get('license')!r}")
    return out


def problems(bundle, sources=TATOEBA):
    out = []
    raw = json.dumps(bundle, ensure_ascii=False)
    out += [f"blocked video {v}" for v in sorted(BLOCKED_VIDEOS) if v in raw]
    items, units = bundle.get("items"), bundle.get("units")
    if not isinstance(items, list) or not isinstance(units, list):
        return out + ["items or units missing"]
    ids = [i.get("id") for i in items]
    if len(ids) != len(set(ids)):
        out.append("duplicate item id")
    for i in items:
        out += [f"{i.get('id')}: {p}" for p in item_problems(i, bundle.get("lang"), sources)]
    known = set(ids)
    for u in units:
        if u.get("kind") == "episode" or str(u.get("id")).startswith("episode:"):
            out.append(f"{u.get('id')}: episode unit")
        if not u.get("itemIds") or not set(u["itemIds"]) <= known:
            out.append(f"{u.get('id')}: unknown item")
    return out


def check(bundle, sources=TATOEBA):
    found = problems(bundle, sources)
    if found:
        raise ProvenanceError(f"{bundle.get('lang')}: {len(found)} problems, first: {'; '.join(found[:5])}")

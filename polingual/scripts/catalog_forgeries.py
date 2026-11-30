import copy
import hashlib
import json


def right(item):
    return item["rights"]["text"]


def add_media(item, out, kind, data, block, people):
    digest = hashlib.sha256(data).hexdigest()
    name = f"media/{digest}.{'mp3' if kind == 'audio' else 'png'}"
    (out / name).parent.mkdir(parents=True, exist_ok=True)
    (out / name).write_bytes(data)
    item["rights"][kind] = copy.deepcopy(right(item))
    item["pages"][0][kind] = {
        "file": name, "sha256": digest, "bytes": len(data), "type": "audio/mpeg" if kind == "audio" else "image/png",
        "sourceUrl": f"https://evil.example/{kind}", "block": block,
        "match": {"status": "verified", "checkedBy": "script", "method": "listened" if kind == "audio" else "viewed"}}
    if kind == "audio":
        item["spokenLanguage"] = item["lang"]
        item["credits"]["narrators"] = people
    else:
        item["credits"]["illustrators"] = people


def replace_page(item):
    item["pages"][0].update(text="Unrelated.", tokens=[{"start": 0, "end": 9, "lemma": "unrelated"}])


FORGERIES = {
    "invented evidence": lambda i, e, o: right(i).update(humanEvidence=[{"statement": "made up", "url": "https://evil.example/"}]),
    "noncommercial licence check": lambda i, e, o: right(i)["licenseChecks"].update(page="BY-NC 4.0"),
    "all rights reserved check": lambda i, e, o: right(i)["licenseChecks"].update(original="all rights reserved"),
    "share-alike in text and entry": lambda i, e, o: (right(i).update(license="CC BY-SA 4.0"), e.update(license="CC BY-SA 4.0")),
    "unrelated people": lambda i, e, o: right(i).update(people=["Nobody"]),
    "sourceBeta false": lambda i, e, o: e.update(sourceBeta=False),
    "level above source level": lambda i, e, o: (i.update(level="B2"), i["sourceLevel"].update(value=1)),
    "other source": lambda i, e, o: i.update(source="librivox"),
    "empty tokens": lambda i, e, o: i["pages"][0].update(tokens=[]),
    "replaced page": lambda i, e, o: replace_page(i),
    "text bytes as mp3": lambda i, e, o: add_media(i, o, "audio", b"not audio", 2, ["Invented Narrator"]),
    "five-byte png": lambda i, e, o: add_media(i, o, "image", b"\x89PNG\r", 2, ["Invented Painter"]),
}


def forge(out, change):
    path = out / "catalog.json"
    catalog = json.loads(path.read_text(encoding="utf-8"))
    entry = catalog["items"][0]
    item = json.loads((out / entry["file"]).read_text(encoding="utf-8"))
    change(item, entry, out)
    data = (json.dumps(item, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()
    digest = hashlib.sha256(data).hexdigest()
    (out / entry["file"]).unlink()
    entry["file"] = f"items/{item['lang']}/{item['id']}.{digest[:12]}.json"
    (out / entry["file"]).write_bytes(data)
    entry.update({k: item[k] for k in ("level", "source", "credits", "spokenLanguage") if k in item})
    entry.update(bytes=len(data), sha256=digest)
    path.write_text(json.dumps(catalog, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")

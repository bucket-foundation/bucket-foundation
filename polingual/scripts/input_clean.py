#!/usr/bin/env python3
import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import input_bundle as ib
import input_provenance as prov

OLD = {"de": "de.e629bd0b92cd.json", "en": "en.7c1b1e9995cf.json", "es": "es.32b6f1d49094.json",
       "fr": "fr.87921aeb706c.json", "it": "it.eef23380c0ae.json", "ja": "ja.85391d7a3d4b.json",
       "pt": "pt.94af632f546f.json"}
MARKER = "NEVER-RESTORE.txt"
ROLLBACK_RELEASE = "rollback-1"


def named(bundle):
    body = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
    return f"{bundle['lang']}.{hashlib.sha256(body).hexdigest()[:12]}.json", body


def dump_manifest(manifest):
    return (json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode()


def read_evidence(root):
    if not (root / MARKER).is_file():
        sys.exit(f"input_clean: {root} has no {MARKER}")
    manifest = json.loads((root / "manifest.json").read_text())
    bundles = {}
    for lang, entry in manifest["langs"].items():
        body = (root / entry["file"]).read_bytes()
        if hashlib.sha256(body).hexdigest()[:12] != entry["file"].split(".")[-2]:
            sys.exit(f"input_clean: {entry['file']} does not match its hash")
        bundles[lang] = json.loads(body)
    if {l: manifest["langs"][l]["file"] for l in OLD} != OLD:
        sys.exit("input_clean: evidence manifest does not name the seven known files")
    return manifest, bundles


def strip(bundle):
    out = copy.deepcopy(bundle)
    out["units"] = [u for u in out["units"] if u["kind"] != "episode"]
    out["items"] = [i for i in out["items"] if not i.get("media")]
    out["coverage"] = ib.coverage(out["items"])
    return out


def diff_problems(old, new):
    out = []
    if [i for i in old["items"] if i["source"]["name"] == "tatoeba"] != new["items"]:
        out.append("Tatoeba items changed")
    if [u for u in old["units"] if u["kind"] != "episode"] != new["units"]:
        out.append("sentence units changed")
    if any(i["source"]["name"] != "youtube" or not i.get("media") for i in old["items"] if i["source"]["name"] != "tatoeba"):
        out.append("a removed item is not a video caption")
    skip = ("items", "units", "coverage")
    if {k: v for k, v in old.items() if k not in skip} != {k: v for k, v in new.items() if k not in skip}:
        out.append("another field changed")
    return out


def clean_set(manifest, bundles):
    manifest = copy.deepcopy(manifest)
    manifest["inputs"].pop("videos", None)
    files, report = {}, {}
    for lang, old in bundles.items():
        entry = manifest["langs"][lang]
        if lang not in OLD:
            prov.check(old)
            files[entry["file"]] = named(old)[1]
            continue
        new = strip(old)
        found = diff_problems(old, new)
        if found:
            sys.exit(f"input_clean: {lang}: {found}")
        prov.check(new)
        name, body = named(new)
        files[name] = body
        entry.update(file=name, items=len(new["items"]), units=len(new["units"]), coverage=new["coverage"])
        report[lang] = {"old": OLD[lang], "new": name,
                        "items": {"before": len(old["items"]), "kept": len(new["items"]), "removed": len(old["items"]) - len(new["items"])},
                        "units": {"before": len(old["units"]), "kept": len(new["units"]), "removed": len(old["units"]) - len(new["units"])},
                        "translationsRemoved": sum(bool(i.get("media") and i.get("translation")) for i in old["items"]),
                        "nonEpisodeDifferences": found}
    files["manifest.json"] = dump_manifest(manifest)
    return files, report


def rollback_set(manifest, bundles):
    files = {}
    out = {k: copy.deepcopy(manifest[k]) for k in ("format", "bandBase", "bandBaseEnv", "credits", "langTags", "lemmaEvaluation")}
    out["release"], out["langs"] = ROLLBACK_RELEASE, {}
    for lang, old in bundles.items():
        items = {i["id"]: i for i in old["items"] if i["source"]["name"] == "tatoeba"}
        units = [u for u in old["units"] if u["kind"] in ("sentence_set", "passage") and all(i in items for i in u["itemIds"])]
        used = [items[i] for u in units for i in u["itemIds"]]
        bundle = {"format": "polingual-input", "version": 1, "lang": lang, "release": ROLLBACK_RELEASE,
                  "attribution": old["attribution"], "coverage": ib.coverage(used), "tatoebaItems": old["tatoebaItems"],
                  "tatoebaIdsMatched": old["tatoebaIdsMatched"], "items": used, "units": units}
        prov.check(bundle)
        name, body = named(bundle)
        files[name] = body
        entry = {k: v for k, v in manifest["langs"][lang].items() if k != "graded"}
        entry.update(file=name, items=len(used), units=len(units), coverage=bundle["coverage"])
        out["langs"][lang] = entry
    files["manifest.json"] = dump_manifest(out)
    return files


def write_set(root, files):
    if root.exists() and any(root.iterdir()):
        sys.exit(f"input_clean: {root} is not empty")
    root.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (root / name).write_bytes(body)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    manifest, bundles = read_evidence(a.evidence)
    clean, report = clean_set(manifest, bundles)
    write_set(a.out / "clean", clean)
    write_set(a.out / "rollback", rollback_set(manifest, bundles))
    (a.out / "diff.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

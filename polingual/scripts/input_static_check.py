#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import input_provenance as prov

BLOCKED_FILES = ("de.e629bd0b92cd.json", "en.7c1b1e9995cf.json", "es.32b6f1d49094.json", "fr.87921aeb706c.json",
                 "it.eef23380c0ae.json", "ja.85391d7a3d4b.json", "pt.94af632f546f.json")
LANG_COUNT = 29
CAPTION_DIRS = ("input", "videos", "watch")


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def check_input(folder, expected):
    out = []
    manifest = folder / "manifest.json"
    if not manifest.is_file():
        return [f"{manifest} is missing"]
    body = manifest.read_bytes()
    if body != expected:
        out.append("manifest differs from the committed one")
    names = [e["file"] for e in json.loads(body)["langs"].values()]
    if len(names) != LANG_COUNT or len(set(names)) != LANG_COUNT:
        out.append(f"manifest lists {len(set(names))} bases, not {LANG_COUNT}")
    found = {p.name for p in folder.glob("*.json")} - {"manifest.json"}
    out += [f"missing base {n}" for n in sorted(set(names) - found)]
    out += [f"unexpected file {n}" for n in sorted(found - set(names))]
    for name in sorted(found & set(names)):
        raw = (folder / name).read_bytes()
        if prov.hashlib.sha256(raw).hexdigest()[:12] != name.split(".")[-2]:
            out.append(f"{name} does not match its hash")
            continue
        out += [f"{name}: {p}" for p in prov.problems(json.loads(raw))[:3]]
    return out


def check_tree(root, static):
    out = []
    terms = (*BLOCKED_FILES, *sorted(prov.BLOCKED_VIDEOS))
    encoded = [(t, t.encode()) for t in terms]
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        raw = path.read_bytes()
        out += [f"{rel} holds {t}" for t, b in encoded if t in rel or b in raw]
        inside = path.is_relative_to(static) and path.relative_to(static).parts[0] in CAPTION_DIRS
        if inside and path.suffix == ".json":
            if any(prov.text_sha(s) in prov.CAPTIONS for s in strings(json.loads(raw))):
                out.append(f"{rel} matches a blocked caption")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--static", type=Path, required=True)
    ap.add_argument("--tree", type=Path)
    ap.add_argument("--manifest", type=Path, required=True)
    a = ap.parse_args(argv)
    try:
        found = check_input(a.static / "input", a.manifest.read_bytes()) + check_tree(a.tree or a.static, a.static)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        found = [f"unreadable: {e}"]
    for line in found[:20]:
        print(f"input_static_check: {line}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())

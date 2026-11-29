#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(__file__))
from common import DB_PATH, PHOTONS_DIR, REPO_ROOT, SEM_DIM, SEMANTIC_BIN  # noqa: E402

CORPUS_DIR = os.path.join(REPO_ROOT, "learning", "app", "corpus")
OUT_JSON = os.path.join(PHOTONS_DIR, "all.json")
MAX_BYTES = 50 * 1024 * 1024
MEANING_CAP = 240
CROSS_K = 12
SAME_K = 8

TOKEN_SPLIT = re.compile(r"[\s,.!?¿¡;:\"'()\[\]{}«»„“”‘’…。、！？،؟]+")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.strip().lower())
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def add(out: dict, lang: str, surface, gloss: str | None, concept: str | None) -> None:
    if not isinstance(surface, str):
        return
    surface = surface.strip()
    if not surface or not lang:
        return
    key = (lang, surface)
    cur = out.get(key)
    if cur is None:
        out[key] = {"gloss": gloss, "concept": concept}
    else:
        cur["gloss"] = cur["gloss"] or gloss
        cur["concept"] = cur["concept"] or concept


def add_with_tokens(out: dict, lang: str, text, gloss: str | None, concept: str | None) -> None:
    if not isinstance(text, str):
        return
    add(out, lang, text, gloss, concept)
    parts = [t for t in TOKEN_SPLIT.split(text) if t]
    if len(parts) > 1:
        for t in parts:
            add(out, lang, t, None, None)


def deck_words(corpus_dir: str) -> dict:
    out: dict = {}
    load = lambda name: json.load(open(os.path.join(corpus_dir, name), encoding="utf-8"))
    core = load("lang-core.json")
    for atom in core.get("atoms", []):
        gloss = atom.get("gloss")
        for lang, f in (atom.get("forms") or {}).items():
            add_with_tokens(out, lang, (f or {}).get("word"), gloss, atom.get("id"))
    phrases = load("lang-phrases.json")
    for ph in phrases.get("phrases", []):
        for lang, text in (ph.get("forms") or {}).items():
            add_with_tokens(out, lang, text, ph.get("en"), ph.get("id"))
    cognates = load("lang-cognates.json")
    for cid, c in (cognates.get("concepts") or {}).items():
        for lang, f in (c.get("forms") or {}).items():
            add_with_tokens(out, lang, (f or {}).get("word"), c.get("gloss"), cid)
    layers = load("lang-layers.json")
    for lang, m in (layers.get("forms") or {}).items():
        for cid, w in m.items():
            add_with_tokens(out, lang, w, cid, cid)
    for cid, by_lang in (layers.get("conjugation") or {}).items():
        for lang, conj in by_lang.items():
            add_with_tokens(out, lang, conj.get("infinitive"), cid, cid)
            for tense in ("present", "past"):
                for w in conj.get(tense) or []:
                    add_with_tokens(out, lang, w, None, None)
    for ff in layers.get("falseFriends") or []:
        add(out, ff.get("lang"), ff.get("word"), ff.get("means"), ff.get("itemId"))
    return out


def row_to_photon(r) -> dict:
    (pid, kind, lang, surface, meaning, tier, branch_csv, pos, ipa, _row, src, uri, cap) = r
    return {
        "id": pid, "kind": kind, "lang": lang, "surface": surface,
        "meaning_en": (meaning or "")[:MEANING_CAP], "tier": tier,
        "branch": [b for b in (branch_csv or "").split(",") if b],
        "pos": pos, "ipa": ipa,
        "provenance": {"source": src, "source_uri": uri, "captured_at": cap},
    }


COLS = ("id,kind,lang,surface,meaning_en,tier,branch_csv,pos,ipa,semantic_row,"
        "provenance_source,provenance_uri,captured_at")


def list_counts(photons: list) -> dict:
    counts: dict = {}
    for p in photons:
        for key in ("means_like", "means_like_same"):
            if p.get(key):
                counts[(p["lang"], key)] = counts.get((p["lang"], key), 0) + 1
    return counts


LIST_KEYS = ("means_like", "means_like_same")
OUT_REL = "_intake/photons/all.json"


def read_baseline(ref: str, repo: str = REPO_ROOT, rel: str = OUT_REL) -> list:
    try:
        raw = subprocess.run(["git", "-C", repo, "show", f"{ref}:{rel}"], check=True, capture_output=True).stdout
        photons = json.loads(raw)
    except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError) as exc:
        raise SystemExit(f"cannot read baseline {ref}:{rel}: {exc}")
    if not isinstance(photons, list) or not photons:
        raise SystemExit(f"baseline {ref}:{rel} holds no photons")
    return photons


def dangling_references(photons: list) -> list:
    ids = {p["id"] for p in photons}
    return [(p["id"], key, ref[0]) for p in photons for key in LIST_KEYS for ref in p.get(key) or [] if ref[0] not in ids]


def close_references(out: dict, base_ids: set, by_id: dict) -> tuple[int, int]:
    added = dropped = 0
    while True:
        wanted = {ref[0] for p in out.values() for key in LIST_KEYS for ref in p.get(key) or [] if ref[0] not in out}
        wanted = {w for w in wanted if w in by_id}
        if not wanted:
            break
        for pid in sorted(wanted):
            out[pid] = row_to_photon(by_id[pid])
            added += 1
    for pid, p in out.items():
        if pid in base_ids:
            continue
        for key in LIST_KEYS:
            if p.get(key):
                kept = [ref for ref in p[key] if ref[0] in out]
                dropped += len(p[key]) - len(kept)
                p[key] = kept
    return added, dropped


def assert_lists_kept(base: list, photons: list) -> None:
    dangling = dangling_references(photons)
    if dangling:
        raise SystemExit(f"{len(dangling)} dangling neighbour references, first {dangling[0]}")
    before = list_counts(base)
    after = list_counts(photons)
    dropped = {f"{lang}:{key}": [n, after.get((lang, key), 0)] for (lang, key), n in before.items() if after.get((lang, key), 0) < n}
    if dropped:
        raise SystemExit(f"neighbour lists dropped: {json.dumps(dropped, ensure_ascii=False)}")
    by_id = {p["id"]: p for p in photons}
    changed = [p["id"] for p in base if by_id[p["id"]] != p]
    if changed:
        raise SystemExit(f"{len(changed)} existing entries changed, first {changed[0]}")


def build(corpus_dir: str, db_path: str, sem_bin: str, base: list, out_json: str) -> dict:
    import numpy as np

    words = deck_words(corpus_dir)
    conn = sqlite3.connect(db_path)
    rows = conn.execute(f"SELECT {COLS} FROM photons").fetchall()
    by_id = {r[0]: r for r in rows}
    exact: dict = {}
    loose: dict = {}
    for r in rows:
        exact.setdefault((r[2], r[3]), r[0])
        loose.setdefault((r[2], norm(r[3])), r[0])

    matched: dict = {}
    missing: dict = {}
    for (lang, surface), info in words.items():
        pid = exact.get((lang, surface)) or loose.get((lang, norm(surface)))
        if pid:
            matched[(lang, surface)] = pid
        else:
            missing[(lang, surface)] = info

    sem_rows = sorted({by_id[p][9] for p in matched.values() if by_id[p][9] is not None})
    n = len(rows)
    mat = np.memmap(sem_bin, dtype="<f4", mode="r", shape=(os.path.getsize(sem_bin) // (4 * SEM_DIM), SEM_DIM))
    row_to_id = np.empty(mat.shape[0], dtype=object)
    lang_codes: dict = {}
    row_lang = np.full(mat.shape[0], -1, dtype=np.int32)
    for r in rows:
        if r[9] is not None and r[9] < mat.shape[0]:
            row_to_id[r[9]] = r[0]
            row_lang[r[9]] = lang_codes.setdefault(r[2], len(lang_codes))
    valid = np.array([x is not None for x in row_to_id])
    vecs = np.asarray(mat, dtype=np.float32)
    norms = np.linalg.norm(vecs, axis=1)
    norms[norms == 0] = 1
    vecs = vecs / norms[:, None]
    vecs[~valid] = 0

    neighbors: dict = {}
    for i in range(0, len(sem_rows), 256):
        q_rows = np.array(sem_rows[i:i + 256])
        sims = vecs[q_rows] @ vecs.T
        sims[np.arange(len(q_rows)), q_rows] = -2
        sims[:, ~valid] = -2
        for j, qr in enumerate(q_rows):
            s = sims[j]
            cross = np.argpartition(-s, CROSS_K)[:CROSS_K]
            cross = cross[np.argsort(-s[cross])]
            same_mask = row_lang == row_lang[qr]
            ss = np.where(same_mask, s, -2)
            same = np.argpartition(-ss, SAME_K)[:SAME_K]
            same = same[np.argsort(-ss[same])]
            neighbors[row_to_id[qr]] = {
                "cross": [[row_to_id[k], round(float(s[k]), 3)] for k in cross if s[k] > -2],
                "same": [[row_to_id[k], round(float(ss[k]), 3)] for k in same if ss[k] > -2],
            }

    out: dict = {p["id"]: json.loads(json.dumps(p)) for p in base}
    base_ids = set(out)

    def ensure(pid: str) -> dict:
        if pid not in out:
            out[pid] = row_to_photon(by_id[pid])
        return out[pid]

    for pid in sorted(set(matched.values())):
        p = ensure(pid)
        nb = neighbors.get(pid)
        if nb and pid not in base_ids:
            p["means_like"] = nb["cross"]
            p["means_like_same"] = nb["same"]
            for nid, _ in nb["cross"] + nb["same"]:
                ensure(nid)

    en_by_concept: dict = {}
    for (lang, surface), info in words.items():
        if lang == "en" and info["concept"] and (lang, surface) in matched:
            en_by_concept.setdefault(info["concept"], matched[(lang, surface)])

    for (lang, surface), info in sorted(missing.items()):
        pid = f"photon:word:{lang}:{surface}"
        if pid in out:
            continue
        p = {
            "id": pid, "kind": "word", "lang": lang, "surface": surface,
            "meaning_en": (info["gloss"] or "")[:MEANING_CAP], "tier": "deck",
            "branch": ["10-linguistics"], "pos": None, "ipa": None,
            "provenance": {"source": "deck", "source_uri": "learning/app/corpus", "captured_at": ""},
        }
        anchor = en_by_concept.get(info["concept"]) if info["concept"] else None
        if anchor and anchor in neighbors:
            p["means_like"] = [[anchor, 1.0]] + neighbors[anchor]["cross"][: CROSS_K - 1]
        out[pid] = p

    closed_added, closed_dropped = close_references(out, base_ids, by_id)
    photons = list(out.values())
    assert_lists_kept(base, photons)
    body = json.dumps(photons, ensure_ascii=False, separators=(",", ":"))
    size = len(body.encode("utf-8"))
    if size > MAX_BYTES:
        raise SystemExit(f"all.json would be {size} bytes, over {MAX_BYTES}")
    with open(out_json, "w", encoding="utf-8") as f:
        f.write(body)
    return {
        "deck_words": len(words), "matched": len(matched), "stubbed": len(missing),
        "with_means_like": sum(1 for p in photons if p.get("means_like")),
        "photons": len(photons), "bytes": size,
        "closure_added": closed_added, "closure_dropped": closed_dropped,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=CORPUS_DIR)
    ap.add_argument("--db", default=DB_PATH)
    ap.add_argument("--semantic", default=SEMANTIC_BIN)
    ap.add_argument("--baseline-ref", required=True)
    ap.add_argument("--out", default=OUT_JSON)
    a = ap.parse_args()
    print(json.dumps(build(a.corpus, a.db, a.semantic, read_baseline(a.baseline_ref), a.out), indent=2))


if __name__ == "__main__":
    main()

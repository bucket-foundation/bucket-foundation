import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import build_deck_slice as slice_builder
from common import SEM_DIM

COLUMNS = "id,kind,lang,surface,meaning_en,tier,branch_csv,pos,ipa,semantic_row,provenance_source,provenance_uri,captured_at"
LANGS = ["en", "es", "it", "fr", "de", "nl", "pt", "ru", "ja", "zh", "ko", "ar", "hi", "el"]


def photon(pid, lang, surface, **extra):
    return {"id": pid, "kind": "word", "lang": lang, "surface": surface, "meaning_en": "x", "tier": "deck", "branch": [],
            "pos": None, "ipa": None, "provenance": {"source": "deck", "source_uri": "u", "captured_at": ""}, **extra}


class Fixture:
    def __init__(self, root, agua_row):
        self.root = root
        self.corpus = os.path.join(root, "corpus")
        os.makedirs(self.corpus)
        files = {
            "lang-core.json": {"atoms": [{"id": "c1", "gloss": "water", "forms": {"es": {"word": "agua"}, "it": {"word": "acqua"}}}]},
            "lang-phrases.json": {"phrases": []},
            "lang-cognates.json": {"concepts": {}},
            "lang-layers.json": {},
        }
        for name, body in files.items():
            with open(os.path.join(self.corpus, name), "w", encoding="utf-8") as f:
                json.dump(body, f)
        self.db = os.path.join(root, "index.sqlite")
        conn = sqlite3.connect(self.db)
        conn.execute(f"CREATE TABLE photons ({COLUMNS})")
        rows = [("photon:word:es:agua", "word", "es", "agua", "water", "deck", "", None, None, agua_row, "s", "u", "c")]
        for i, lang in enumerate(LANGS):
            rows.append((f"photon:word:{lang}:w{i}", "word", lang, f"w{i}", "m", "deck", "", None, None, i + 1, "s", "u", "c"))
        conn.executemany(f"INSERT INTO photons ({COLUMNS}) VALUES ({','.join('?' * 13)})", rows)
        conn.commit()
        conn.close()
        self.semantic = os.path.join(root, "sem.bin")
        rng = np.random.default_rng(1)
        rng.standard_normal((len(LANGS) + 1, SEM_DIM)).astype("<f4").tofile(self.semantic)
        self.baseline = []
        self.out = os.path.join(root, "out.json")

    def write_base(self, photons):
        self.baseline = photons

    def run(self):
        return slice_builder.build(self.corpus, self.db, self.semantic, self.baseline, self.out)

    def result(self):
        with open(self.out, encoding="utf-8") as f:
            return json.load(f)


GONE = [photon("photon:word:gone", "en", "gone"), photon("photon:word:gone2", "en", "gone2")]
OLD_LISTS = {"means_like": [["photon:word:gone", 0.5]], "means_like_same": [["photon:word:gone2", 0.4]]}


class BuildKeepsExistingLists(unittest.TestCase):
    def test_lists_survive_when_the_vector_row_is_missing(self):
        with tempfile.TemporaryDirectory() as root:
            fx = Fixture(root, agua_row=None)
            base = [photon("photon:word:es:agua", "es", "agua", **OLD_LISTS), photon("photon:word:grc:old", "grc", "old", **OLD_LISTS), *GONE]
            fx.write_base(base)
            fx.run()
            kept = {p["id"]: p for p in fx.result()}
            for entry in base:
                self.assertEqual(kept[entry["id"]], entry)

    def test_existing_lists_are_not_replaced_when_neighbours_exist(self):
        with tempfile.TemporaryDirectory() as root:
            fx = Fixture(root, agua_row=0)
            base = [photon("photon:word:es:agua", "es", "agua", **OLD_LISTS), *GONE]
            fx.write_base(base)
            fx.run()
            kept = {p["id"]: p for p in fx.result()}
            self.assertEqual(kept["photon:word:es:agua"], base[0])

    def test_a_new_matched_word_gets_sourced_neighbours(self):
        with tempfile.TemporaryDirectory() as root:
            fx = Fixture(root, agua_row=0)
            fx.write_base([])
            fx.run()
            kept = {p["id"]: p for p in fx.result()}
            self.assertTrue(kept["photon:word:es:agua"]["means_like"])

    def test_the_build_fails_when_a_language_loses_a_list(self):
        base = [photon("a", "es", "a", **OLD_LISTS)]
        with self.assertRaises(SystemExit):
            slice_builder.assert_lists_kept(base, [photon("a", "es", "a")])

    def test_the_build_fails_when_an_existing_entry_changes(self):
        base = [photon("a", "es", "a", **OLD_LISTS)]
        with self.assertRaises(SystemExit):
            slice_builder.assert_lists_kept(base, [{**base[0], "meaning_en": "other"}])

    def test_a_regressed_local_file_does_not_change_the_result(self):
        with tempfile.TemporaryDirectory() as root:
            fx = Fixture(root, agua_row=None)
            base = [photon("photon:word:es:agua", "es", "agua", **OLD_LISTS), *GONE]
            fx.write_base(base)
            with open(fx.out, "w", encoding="utf-8") as f:
                json.dump([photon("photon:word:es:agua", "es", "agua")], f)
            fx.run()
            self.assertEqual({p["id"]: p for p in fx.result()}["photon:word:es:agua"], base[0])

    def test_the_build_fails_on_a_dangling_reference(self):
        with self.assertRaises(SystemExit):
            slice_builder.assert_lists_kept([], [photon("a", "es", "a", means_like=[["missing", 0.5]])])

    def test_references_to_indexed_ids_are_added_and_unindexed_ones_dropped_from_new_entries(self):
        with tempfile.TemporaryDirectory() as root:
            fx = Fixture(root, agua_row=0)
            fx.write_base([photon("photon:word:en:w0", "en", "w0", means_like=[["photon:word:es:agua", 0.9]])])
            out = {"new": photon("new", "es", "new", means_like=[["photon:word:it:w2", 0.9], ["photon:word:gone", 0.8]]),
                   "photon:word:en:w0": fx.baseline[0]}
            conn = sqlite3.connect(fx.db)
            by_id = {r[0]: r for r in conn.execute(f"SELECT {COLUMNS} FROM photons").fetchall()}
            added, dropped = slice_builder.close_references(out, {"photon:word:en:w0"}, by_id)
            self.assertEqual((added, dropped), (2, 1))
            self.assertIn("photon:word:it:w2", out)
            self.assertEqual(out["new"]["means_like"], [["photon:word:it:w2", 0.9]])
            self.assertEqual(slice_builder.dangling_references(list(out.values())), [])


class Baseline(unittest.TestCase):
    def test_an_unreadable_baseline_fails_with_a_clear_error(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            with self.assertRaises(SystemExit) as caught:
                slice_builder.read_baseline("no-such-ref", repo)
            self.assertIn("cannot read baseline", str(caught.exception))

    def test_a_committed_baseline_is_read_through_git(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True)
            os.makedirs(os.path.join(repo, "_intake", "photons"))
            with open(os.path.join(repo, slice_builder.OUT_REL), "w", encoding="utf-8") as f:
                json.dump([photon("a", "es", "a")], f)
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
            subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
            subprocess.run(["git", "-C", repo, "commit", "-q", "-m", "x"], check=True, env=env)
            self.assertEqual(slice_builder.read_baseline("HEAD", repo)[0]["id"], "a")


class ShippedSlice(unittest.TestCase):
    def test_the_shipped_slice_has_no_dangling_references(self):
        with open(slice_builder.OUT_JSON, encoding="utf-8") as f:
            photons = json.load(f)
        self.assertEqual(slice_builder.dangling_references(photons)[:3], [])


if __name__ == "__main__":
    unittest.main()

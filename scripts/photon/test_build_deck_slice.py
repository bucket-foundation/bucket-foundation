import json
import os
import sqlite3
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
        self.base = os.path.join(root, "base.json")
        self.out = os.path.join(root, "out.json")

    def write_base(self, photons):
        with open(self.base, "w", encoding="utf-8") as f:
            json.dump(photons, f, ensure_ascii=False, separators=(",", ":"))

    def run(self):
        return slice_builder.build(self.corpus, self.db, self.semantic, self.base, self.out)

    def result(self):
        with open(self.out, encoding="utf-8") as f:
            return json.load(f)


OLD_LISTS = {"means_like": [["photon:word:gone", 0.5]], "means_like_same": [["photon:word:gone2", 0.4]]}


class BuildKeepsExistingLists(unittest.TestCase):
    def test_lists_survive_when_the_vector_row_is_missing(self):
        with tempfile.TemporaryDirectory() as root:
            fx = Fixture(root, agua_row=None)
            base = [photon("photon:word:es:agua", "es", "agua", **OLD_LISTS), photon("photon:word:grc:old", "grc", "old", **OLD_LISTS)]
            fx.write_base(base)
            fx.run()
            kept = {p["id"]: p for p in fx.result()}
            for entry in base:
                self.assertEqual(kept[entry["id"]], entry)

    def test_existing_lists_are_not_replaced_when_neighbours_exist(self):
        with tempfile.TemporaryDirectory() as root:
            fx = Fixture(root, agua_row=0)
            base = [photon("photon:word:es:agua", "es", "agua", **OLD_LISTS)]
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


if __name__ == "__main__":
    unittest.main()

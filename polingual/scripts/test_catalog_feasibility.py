import gzip
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import catalog_feasibility as cf

HEAD = "folded\tsurface_rank\tlemma\tlemma_rank\tderived\n"


def words(prefix, n):
    return [("word", f"{prefix}{k}") for k in range(n)]


def p(t):
    return 1.0 if t[0] == "word" and t[1].startswith("k") else 0.0


def rank(t):
    return 1


class Ranks(unittest.TestCase):
    def test_heads_are_case_folded_ranked_words_without_derived_or_numbers(self):
        ranks, heads = cf.parse_ranks(HEAD + "haus\t5\tHaus\t2\t0\nhäuser\t9\tHaus\t2\t0\nab\t1\tab\t1\t1\n"
                                             "7\t1\t7\t1\t0\nund\t1\tund\t1\t0\nrare\t\trare\t\t0\n")
        self.assertEqual(heads, ["und", "haus"])
        self.assertEqual(ranks["häuser"], 2)

    def test_table_must_match_the_tracked_hash(self):
        raw = (HEAD + "und\t1\tund\t1\t0\n").encode()
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "de.tsv.gz").write_bytes(gzip.compress(raw))
            good = {"languages": {"de": {"table_sha256": hashlib.sha256(raw).hexdigest()}}}
            self.assertEqual(cf.load_ranks("de", good, Path(d))[1], ["und"])
            with self.assertRaises(SystemExit):
                cf.load_ranks("de", {"languages": {"de": {"table_sha256": "0"}}}, Path(d))


class Selector(unittest.TestCase):
    def allows(self, tokens):
        return cf.selector_allows(tokens, p, rank)

    def test_band_new_words_gloss_budget_and_size(self):
        self.assertTrue(self.allows(words("k", 39) + words("u", 1)))
        self.assertFalse(self.allows(words("k", 38) + words("u", 1)))
        self.assertFalse(self.allows(words("k", 40)))
        self.assertTrue(self.allows(words("k", 36) + words("u", 4)))
        self.assertFalse(self.allows(words("k", 35) + words("u", 5)))
        self.assertFalse(self.allows(words("k", 99) + words("u", 1)))

    def test_unmapped_tokens_count_as_unknown_even_for_a_known_spelling(self):
        tokens = words("k", 36) + [("unmapped", "k0")] * 4
        self.assertEqual(cf.raw_coverage(tokens, p), 0.9)
        self.assertEqual(cf.raw_coverage([("unmapped", "k0")], p), 0.0)

    def test_raw_floor_applies_on_top_of_the_selector(self):
        tokens = words("k", 34) + words("u", 2) + [("word", "v")] * 2 + [("word", "w")] * 2
        self.assertTrue(cf.selector_allows(tokens, p, rank))
        self.assertIsNone(cf.first_unit([tokens], 0, p, rank))

    def test_port_agrees_with_the_shared_swift_and_web_vectors(self):
        root = json.loads((cf.oc.ib.ROOT / "src/lib/academy/selector-vectors.json").read_text())
        units, checked = {u["id"]: u for u in root["units"]}, {True: 0, False: 0}
        for case in root["cases"]:
            chance, ranks = case["learner"]["p"], case["learner"]["rank"]
            for plan in case["plans"]:
                unit = units[plan["unit"]]
                if unit["media"]:
                    continue
                got = cf.selector_allows([("word", x) for x in unit["lemmas"]], lambda t: chance.get(t[1], 0),
                                         lambda t: ranks.get(t[1], float("inf")),
                                         [("word", x) for x in unit["targets"]])
                self.assertEqual(got, plan["eligible"], (case["name"], plan["unit"]))
                checked[got] += 1
        self.assertTrue(checked[True] and checked[False], checked)


class Units(unittest.TestCase):
    def test_whole_pages_are_added_from_the_saved_page(self):
        pages = [words("u", 30), words("k", 20), words("k", 19) + words("u", 1)]
        self.assertIsNone(cf.first_unit(pages, 0, p, rank))
        self.assertEqual(cf.first_unit(pages, 1, p, rank), (1, 2))
        self.assertIsNone(cf.first_unit(pages, 2, p, rank))

    def test_run_never_passes_120_tokens(self):
        new = words("u", 3)
        self.assertEqual(cf.first_unit([words("k", 117) + new], 0, p, rank), (0, 0))
        self.assertIsNone(cf.first_unit([words("k", 118) + new], 0, p, rank))

    def test_simulation_counts_items_starts_and_runs(self):
        story = [words("k", 20), words("k", 19) + words("u", 1)]
        got = cf.simulate([story], {}, [f"k{n}" for n in range(20)], 100)
        self.assertEqual((got["itemsMatched"], got["units"], got["startPages"], got["runs"]), (1, 1, 2, 1))
        self.assertEqual(got["itemRaw"][0], 39 / 40)

    def test_percentiles_use_nearest_rank(self):
        self.assertEqual([cf.percentile([4, 1, 3, 2], q) for q in (0, 25, 50, 100)], [1, 1, 2, 4])


if __name__ == "__main__":
    unittest.main()

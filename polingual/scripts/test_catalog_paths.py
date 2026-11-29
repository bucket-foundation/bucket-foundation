import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import catalog_paths as cp

HEAD = "folded\tsurface_rank\tlemma\tlemma_rank\tderived\n"


def photon(lang, word, meaning, rank, derived=0):
    return ["id", lang, word, meaning, "noun", None, "functional", rank, derived]


def tokens(text):
    return [("unmapped", w[1:]) if w.startswith("?") else ("word", w) for w in text.split()]


class Lists(unittest.TestCase):
    def test_shipped_words_missing_from_the_table_are_joined(self):
        table = HEAD + "häuser\t9\tHaus\t3\t0\nund\t2\tund\t2\t0\n"
        shipped = [photon("de", "wir", "we", 1), photon("de", "Haus", "house", 3), photon("fr", "nous", "we", 1),
                   photon("de", "x-y", "x", 1, 1), photon("de", "leer", "empty", None)]
        found, heads, head = cp.merged_ranks("de", table, shipped)
        self.assertEqual(heads, ["wir", "und", "haus"])
        self.assertEqual(cp.resolve("de", "Häuser", found, head), "haus")

    def test_lemma_that_is_not_a_word_keeps_its_own_rank(self):
        found, heads, head = cp.merged_ranks("de", HEAD + "dass\t28\t1996\t28\t0\nان\t4\tthe definite noun\t4\t0\n", [],
                                              {"dass": 28, "ان": 4})
        self.assertEqual(heads, ["ان", "dass"])

    def test_bad_lemma_uses_the_words_own_rank_never_its_groups(self):
        table = HEAD + "ein\t14\tein\t14\t0\neinen\t30\tein, with a note\t14\t0\nrar\t\tmissing word\t14\t0\n"
        found, heads, head = cp.merged_ranks("de", table, [], {"ein": 14, "einen": 30})
        self.assertEqual((heads, found["einen"]), (["ein", "einen"], 30))
        self.assertNotIn("rar", found)

    def test_shipped_form_resolves_to_its_lemma(self):
        shipped = [photon("de", "ging", "first-person singular past of gehen", 5), photon("de", "gehen", "to go", 5)]
        found, heads, head = cp.merged_ranks("de", HEAD, shipped)
        self.assertEqual((heads, cp.resolve("de", "ging", found, head)), (["gehen"], "gehen"))

    def test_arabic_marks_and_lemma_loops_are_safe(self):
        found, heads, head = cp.merged_ranks("ar", HEAD + "هذه\t16\tهٰذَا\t11\t0\n", [photon("ar", "هذا", "this", 11)])
        self.assertEqual((heads, cp.resolve("ar", "هَذِهِ", found, head)), (["هذا"], "هذا"))
        self.assertIn(cp.resolve("de", "a", {"a": 1, "b": 1}, {"a": "b", "b": "a"}), ("a", "b"))

    def test_korean_stem_and_chinese_surface(self):
        found = {"있": 13, "하다": 5, "하": 4}
        self.assertEqual(cp.resolve("ko", "있다", found, {}), "있")
        self.assertEqual(cp.resolve("ko", "하다", found, {}), "하다")
        page = {"text": "我们x", "tokens": [{"start": 0, "end": 2, "lemma": "我們"}, {"start": 2, "end": 3, "lemma": "x", "unmapped": True}]}
        self.assertEqual(cp.corrected("zh", page, {}, {}), [("word", "我们"), ("unmapped", "x")])

    def test_direct_list_drops_numbers(self):
        self.assertEqual(cp.direct_ranks([("00", 9.0), ("的", 5.0), ("是", 4.0)])[1], ["的", "是"])


class Paths(unittest.TestCase):
    def test_fewest_words_and_page_order(self):
        text = tokens("k k k k k k a b b b")
        self.assertEqual(cp.words_needed(text, {"k"}, 0.9), ["b"])
        self.assertEqual(cp.words_needed(text, {"k"}, 0.9, page_order=True), ["a", "b"])
        self.assertEqual(cp.words_needed(text, {"k", "b"}, 0.9), [])

    def test_unmapped_tokens_stay_in_the_total_and_cannot_be_taught(self):
        self.assertEqual(cp.words_needed(tokens("k " * 8 + "a ?n"), {"k"}, 0.9), ["a"])
        self.assertIsNone(cp.words_needed(tokens("k " * 8 + "?k ?n"), {"k"}, 0.9))
        self.assertIsNone(cp.words_needed([], {"k"}, 0.9))

    def test_a_missing_card_blocks_its_word(self):
        text = tokens("k k k k k k a b b b")
        self.assertIsNone(cp.words_needed(text, {"k"}, 0.95, {"b"}))
        self.assertEqual(cp.measure(text, {"k"}, {"b"}, set())["0.95"],
                         {"words": 2, "inPageOrder": 2, "haveCard": 1, "haveClearedMeaning": 0, "onlyCards": None,
                          "onlyClearedMeanings": None, "lessonsLowerBound": {"5": 2, "10": 2}})

    def test_one_showing_never_makes_a_word_known(self):
        self.assertEqual([cp.lessons(n, 5) for n in (None, 0, 1, 5, 6)], [None, 0, 2, 2, 3])

    def test_unreachable_stories_rank_last_in_the_median(self):
        self.assertEqual(cp.median([1, None, 3]), 3)
        self.assertIsNone(cp.median([1, None, None]))
        self.assertIsNone(cp.median([]))

    def test_runs_are_whole_pages_of_40_to_120_tokens(self):
        pages = [[("word", "k")] * 30, [("word", "k")] * 20, [("word", "k")] * 100]
        self.assertEqual([(a, b, len(t)) for a, b, t in cp.spans(pages)], [(1, 2, 50), (2, 3, 120), (3, 3, 100)])


class Report(unittest.TestCase):
    def test_every_lesson_column_says_lower_bound(self):
        columns = [c for c in cp.COLUMNS.split("|") if "lesson" in c]
        self.assertEqual(len(columns), 2)
        self.assertTrue(all("lower bound" in c for c in columns))

    def test_both_runs_must_cover_the_same_catalog(self):
        text = "# Gate\n\nCatalog: 1 item, sha256 `abc`.\n" + cp.MARK + "old"
        self.assertNotIn("old", cp.original_section(text, "abc"))
        with self.assertRaises(SystemExit):
            cp.original_section(text, "def")


class Meanings(unittest.TestCase):
    def test_meaning_needs_every_piece_of_its_own_evidence(self):
        full = {"word": "x", **{k: "given" for k in cp.REVIEWED_MEANING}}
        self.assertTrue(cp.meaning_cleared(full))
        for key in cp.REVIEWED_MEANING:
            for bad in ("", " ", None, True):
                self.assertFalse(cp.meaning_cleared({**full, key: bad}), key)

    def test_no_current_card_is_cleared(self):
        for lang in ("ar", "de", "ko", "zh"):
            with_card, cleared = cp.card_sets(lang, cp.cf.fold)
            self.assertGreater(len(with_card), 1000)
            self.assertEqual(cleared, set())


class Gap(unittest.TestCase):
    def test_each_unknown_token_is_counted_once(self):
        page = {"text": "a b c d e", "tokens": [{"start": n * 2, "end": n * 2 + 1, "lemma": w} for n, w in enumerate("abcde")]}
        old = [tokens("a b ?c ?d e")]
        counts, _ = cp.gap("de", [[page]], [old], [old], {"a"}, {"a", "b"}, {"c"})
        self.assertEqual([counts[k] for k in cp.GAP_KINDS], [1, 1, 1, 1])
        self.assertEqual(cp.gap("de", [[page]], [old], [old], {"a"}, set(), set())[0]["no longer known"], 1)


if __name__ == "__main__":
    unittest.main()

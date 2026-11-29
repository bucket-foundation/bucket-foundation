import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ancient_corpus_counts as acc  # noqa: E402
import frequency_ranks as fr


class LemmaOf(unittest.TestCase):
    def test_set_rank_keeps_ipa_source_and_reading(self):
        for extra in (["wiktionary"], ["rules", "kanji"]):
            r = ["id", "ja", "w", "g", "noun", "/a/", "functional", 5, 0] + extra
            fr.set_rank(r, 9, 1)
            self.assertEqual(r, ["id", "ja", "w", "g", "noun", "/a/", "functional", 9, 1] + extra)
        short = ["id", "ja", "w", "g", "noun", None, "functional"]
        fr.set_rank(short, None, 0)
        self.assertEqual(short[7:], [None, 0])

    def test_form_of_meanings(self):
        self.assertEqual(fr.lemma_of("masculine plural of perro"), "perro")
        self.assertEqual(fr.lemma_of("first-person singular preterite indicative of hablar"), "hablar")
        self.assertEqual(fr.lemma_of("plural of casa."), "casa")

    def test_multiword_targets(self):
        self.assertEqual(fr.lemma_of("plural of año luz"), "año luz")
        self.assertEqual(fr.lemma_of("plural of año luz (light year)"), "año luz")
        self.assertEqual(fr.lemma_of("past participle of give up"), "give up")

    def test_plain_meanings(self):
        self.assertIsNone(fr.lemma_of("dog"))
        self.assertIsNone(fr.lemma_of("a piece of cake"))


class Ranks(unittest.TestCase):
    def test_order_and_ties(self):
        r = fr.ranks_from_counts([("b", 2.0), ("a", 2.0), ("C", 5.0), ("c", 1.0)])
        self.assertEqual(r, {"c": 1, "a": 2, "b": 3})

    def test_inflection_folds_to_best_form(self):
        rank = {"perros": 5, "perro": 20, "hablé": 9}
        t = fr.lemma_ranks([("perro", None), ("Perros", "perro"), ("hablar", None), ("hablé", "hablar")], rank)
        self.assertEqual(t["perro"], (20, "perro", 5, False))
        self.assertEqual(t["perros"], (5, "perro", 5, False))
        self.assertEqual(t["hablar"], (None, "hablar", 9, False))
        self.assertEqual(t["hablé"], (9, "hablar", 9, False))

    def test_unranked_lemma(self):
        self.assertEqual(fr.lemma_ranks([("xyz", None)], {})["xyz"], (None, "xyz", None, False))

    def test_hyphen_compound_takes_rarest_part(self):
        rank = {"well": 50, "known": 300}
        t = fr.lemma_ranks([("well-known", None)], rank)
        self.assertEqual(t["well-known"], (300, "well-known", 300, True))

    def test_listed_compound_keeps_own_rank(self):
        t = fr.lemma_ranks([("well-known", None)], {"well-known": 900, "well": 50, "known": 300})
        self.assertEqual(t["well-known"], (900, "well-known", 900, False))

    def test_compound_with_unranked_part_stays_unranked(self):
        t = fr.lemma_ranks([("well-zzq", None)], {"well": 50})
        self.assertEqual(t["well-zzq"], (None, "well-zzq", None, False))

    def test_multiword_lemma_group(self):
        t = fr.lemma_ranks([("año luz", None), ("años luz", "año luz")], {"año": 40, "luz": 200})
        self.assertEqual(t["años luz"], (None, "año luz", 200, True))

    def test_inflection_of_derived_lemma_inherits_flag(self):
        t = fr.lemma_ranks([("well-known", None), ("well-knowns", "well-known")], {"well": 50, "known": 300})
        self.assertTrue(t["well-knowns"][3])
        self.assertEqual(t["well-knowns"][2], 300)

    def test_direct_rank_beats_derived_tie(self):
        t = fr.lemma_ranks([("a-b", None), ("ab", "a-b")], {"a": 1, "b": 7, "ab": 7})
        self.assertEqual(t["ab"], (7, "a-b", 7, False))


class Determinism(unittest.TestCase):
    def test_shipped_blob_is_stable(self):
        rows = [["photon:word:es:perro", "es", "perro", "dog", "noun", None, "functional", 5]]
        self.assertEqual(fr.dump_shipped(rows), fr.dump_shipped([list(r) for r in rows]))

    def test_table_is_stable_under_input_order(self):
        t = {"b": (2, "b", 2, False), "a": (None, "b", 2, True)}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.tsv.gz")
            h1 = fr.write_table(p, t)
            b1 = open(p, "rb").read()
            h2 = fr.write_table(p, dict(reversed(list(t.items()))))
            b2 = open(p, "rb").read()
        self.assertEqual((h1, b1), (h2, b2))


class AncientCorpora(unittest.TestCase):
    def test_corpus_counts_rank_and_carry_licence(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "la.tsv"), "w", encoding="utf-8").write("et\t50\nest\t20\nbad\tx\n")
            open(os.path.join(d, "la.json"), "w", encoding="utf-8").write('{"name": "Perseus", "url": "u", "licence": "CC-BY-SA 4.0"}')
            src = fr.corpus_source("la", d)
            self.assertEqual(src["licence"], "CC-BY-SA 4.0")
            self.assertEqual(fr.ranks_from_counts(src["pairs"]), {"et": 1, "est": 2})
            self.assertIsNone(fr.corpus_source("grc", d))
            self.assertIsNone(fr.corpus_source("la", None))

    def test_greek_grave_folds_to_acute_and_latin_drops_macrons(self):
        self.assertEqual(acc.norm("καὶ", "grc"), acc.norm("καί", "grc"))
        self.assertEqual(acc.norm("Rōma", "la"), "roma")

    def test_tei_reads_body_and_skips_notes(self):
        xml = "<TEI><teiHeader>Header</teiHeader><text><p>Arma virumque<note>editor</note> cano</p></text></TEI>"
        self.assertEqual(list(acc.tei_tokens(xml)), ["Arma", "virumque", "cano"])

    def test_coptic_documents_filter_by_licence(self):
        self.assertTrue(acc.open_licence("<a href='https://creativecommons.org/licenses/by/4.0/'>CC-BY 4.0</a>"))
        self.assertTrue(acc.open_licence("CC BY-SA 3.0 Unported https://creativecommons.org/licenses/by-sa/3.0/"))
        self.assertTrue(acc.open_licence("Coptic text is in public domain. Annotations CC-BY 4.0"))
        self.assertFalse(acc.open_licence("<a href='https://creativecommons.org/licenses/by-nc-sa/4.0/'>CC BY-NC-SA 4.0</a>"))
        self.assertFalse(acc.open_licence("Coptic text (c)2000-2006 by J Warren Wells, for academic use only"))
        self.assertFalse(acc.open_licence(None))
        with tempfile.TemporaryDirectory() as d:
            for name, lic in (("a", "https://creativecommons.org/licenses/by/4.0/"), ("b", "https://creativecommons.org/licenses/by-nc-sa/4.0/")):
                os.makedirs(os.path.join(d, f"{name}_CONLLU"))
                os.makedirs(os.path.join(d, f"{name}_TT"))
                open(os.path.join(d, f"{name}_CONLLU", "doc.conllu"), "w").write("1\tx\t_\n")
                open(os.path.join(d, f"{name}_TT", "doc.tt"), "w").write(f'<meta license="{lic}">')
            skipped = acc.Counter()
            got = [os.path.basename(os.path.dirname(p)) for p in acc.conllu_files(d, skipped)]
            self.assertEqual(got, ["a_CONLLU"])
            self.assertEqual(sum(skipped.values()), 1)

    def test_conllu_reads_forms(self):
        self.assertEqual(list(acc.conllu_tokens("# id\n1\tⲁⲩⲱ\t_\n1-2\tx\t_\n2\tϯ\tⲡⲓ\n")), ["ⲁⲩⲱ", "ⲡⲓ"])


if __name__ == "__main__":
    unittest.main()

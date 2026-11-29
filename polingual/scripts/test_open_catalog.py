import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import jsonschema

sys.path.insert(0, str(Path(__file__).resolve().parent))

import mojibake
import open_catalog as oc
import open_catalog_fetch as of
import open_stories as st

MD = """# Ein Mann

##
Sie sagte: „Komm!“

Er kam.

##
Ende.

##
* License: [CC-BY]
* Text: A. Autor
* Illustration: I. Maler
* Translation: Lisa Birkner
* Language: de
"""
PAGE = """<h1><span class="def">Ein Mann</span></h1>
<audio id="audio01" src="/a/01.mp3"></audio>
<div class="column level2-txt def"><h3>Sie sagte: „Komm!“ Er kam.</h3></div><audio id="audio02" src="/a/02.mp3"></audio>
<div class="column level2-txt def"><h3>Ende.</h3></div><audio id="audio03" src="/a/03.mp3"></audio>
<div id="colophon"><h5><span class="colophon-heading">Written by:</span> A. Autor</h5>
<h5><span class="colophon-heading">Illustrated by:</span> I. Maler</h5>
<h5><span class="colophon-heading">Translated by:</span> Lisa Birkner</h5>
<h5><span class="colophon-heading">Read by:</span> Jula Eberth</h5>
<h5><span class="colophon-heading">Level:</span> <a>Level 2</a></h5>
<h5><span class="colophon-heading">Source:</span> <a href="https://africanstorybook.org/reader.php?id=918">x</a></h5>
<a href="https://creativecommons.org/licenses/by/4.0/">CC</a></div>"""
ASB = {"authors": ["A. Autor"], "translators": [], "licence": "BY 4.0"}


def check(md=MD, dated=MD, page=PAGE, images="BY 4.0", audio="BY 4.0", asb=ASB, lang="de"):
    wrap = lambda t: {"raw": t.encode(), "repo": "r", "commit": "c", "name": "n"} if t else None
    return oc.check_story(lang, "0001", wrap(md), wrap(dated), oc.site_page(page.encode()) if page else None,
                          images, audio, asb)


class Mojibake(unittest.TestCase):
    def test_each_pattern_is_found(self):
        bad = ["azad" + "ó".encode().decode("latin-1") + "n", "real – x".encode().decode("cp1252"), "voilÃ ", "ditÂ : oui",
               "Привет".encode().decode("cp1251", "replace"), "a\x9db", "a�b", "voil√† tout", "&eacute;t&eacute;",
               "&#x1E12;uvha", "cora?ao", "السلام".encode().decode("latin-1")]
        for text in bad:
            self.assertTrue(mojibake.found(text), text)

    def test_every_accented_letter_survives_the_double_encoding_check(self):
        for c in "áéíóúñçãõâêôàèìòùäöüßåøæœ¿¡«»–—“”’…łşğıřžæ":
            self.assertTrue(mojibake.found("x" + c.encode().decode("latin-1") + "x"), c)

    def test_clean_text_in_many_scripts_passes(self):
        good = ["¡Árbol! ¿Qué? «Été» – “oui”", "„großes Ausmaß“ betont", "NÃO, SÃO PAULO, CORAÇÃO", "PÂTÉ, ÂGE",
                "Привет, Россия! Ёлка", "Ελληνικά; «ναι»", "مرحبا بك، كيف حالك؟", "گربه‌ها", "नमस्ते।", "தமிழ்",
                "你好。“再见”", "こんにちは", "안녕하세요", "Tiếng Việt: ĐÃ ĐẾN", "İstanbul’da", "https://a.com/x?v=ab"]
        for text in good:
            self.assertEqual(mojibake.found(text), [], text)

    def test_undecodable_bytes_are_not_replaced(self):
        self.assertIsNone(mojibake.decode("é".encode("latin-1")))
        self.assertEqual(mojibake.decode("﻿é".encode()), "é")

    def test_legacy_builder_drops_corrupt_books(self):
        self.assertFalse(st.clean({"title": "ok", "pages": ["fine", "azadÃ³n"]}))
        self.assertTrue(st.clean({"title": "ok", "pages": ["azadón"]}))

    def test_asb_parser_fails_closed_on_bad_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "1.html"
            p.write_bytes(b"<p>caf\xe9</p>")
            self.assertEqual(st.asb_page_html(p), ([], {}, []))


class Story(unittest.TestCase):
    def test_pages_keep_order_and_punctuation_and_join_source_lines(self):
        self.assertEqual(oc.story(MD.encode())["pages"], ["Sie sagte: „Komm!“ Er kam.", "Ende."])
        zh = "# 书\n\n##\n他说：\n“来！”\n\n##\n* License: [CC-BY]\n* Language: zh\n"
        self.assertEqual(oc.story(zh.encode())["pages"], ["他说：“来！”"])

    def test_right_to_left_pages_are_read(self):
        page = oc.site_page(PAGE.replace("<h3>", '<h3 dir="rtl">').replace("<h1>", '<h1 dir="rtl">').encode())
        self.assertEqual((page["title"], len(page["pages"])), ("Ein Mann", 2))

    def test_quote_style_is_not_a_word_change(self):
        self.assertTrue(oc.same_words(['"Komm", said Tom\'s'], ["“Komm”, said Tom’s"]))
        self.assertFalse(oc.same_words(["plusieurs problèmes"], ["beaucoup de problèmes"]))

    def test_last_text_page_is_kept_when_credits_are_missing(self):
        self.assertEqual(oc.story(b"# T\n\n##\na\n\n##\nb\n")["pages"], ["a", "b"])

    def test_site_page_credits_and_audio(self):
        p = oc.site_page(PAGE.encode())
        self.assertEqual((p["readers"], p["level"], p["asb"], p["licences"]), (["Jula Eberth"], 2, "918", ["BY 4.0"]))
        row = oc.listen_row("de", "0001", p, oc.story(MD.encode()), "BY 4.0", [])
        self.assertTrue(row["titleTrack"])
        self.assertTrue(row["textMatchesDated"])

    def test_spans_are_utf16_and_keep_punctuation_outside(self):
        text = "😀 „Komm!“ Komm"
        got = oc.spans(text, [{"surface": "Komm", "lemma": "kommen"}, {"surface": "Komm", "lemma": "kommen"}])
        raw = text.encode("utf-16-le")
        self.assertEqual([raw[t["start"] * 2:t["end"] * 2].decode("utf-16-le") for t in got], ["Komm", "Komm"])
        self.assertLess(got[0]["end"], got[1]["start"])

    def test_han_script(self):
        self.assertEqual(oc.han_script("这个国家很漂亮"), "Hans")
        self.assertEqual(oc.han_script("這個國家很漂亮"), "Hant")
        self.assertEqual(oc.han_script("这個"), "unknown")
        self.assertEqual(oc.han_script("山水"), "unknown")


class Gate(unittest.TestCase):
    def reasons(self, **kw):
        return check(**kw)[1]

    def test_full_evidence_clears(self):
        self.assertEqual(self.reasons(), [])

    def test_licence_conflict_or_gap_stays_uncleared(self):
        conflict = "licence version conflict between sources"
        gap = "licence version unverified at a source"
        self.assertIn(conflict, self.reasons(page=PAGE.replace("by/4.0", "by/3.0")))
        self.assertIn(conflict, self.reasons(images="BY 3.0"))
        self.assertIn(conflict, self.reasons(audio="BY 3.0"))
        self.assertIn(conflict, self.reasons(asb={**ASB, "licence": "BY 3.0"}))
        self.assertIn(gap, self.reasons(asb=None))
        self.assertIn(gap, self.reasons(images=None))
        self.assertEqual(oc.rights_problem(dict.fromkeys("abcd", "BY-NC 4.0")), "licence bars paid use")

    def test_current_nc_tag_blocks_older_open_text(self):
        self.assertIn("licence bars paid use", self.reasons(md=MD.replace("[CC-BY]", "[CC-BY-NC]")))

    def test_undated_text_or_missing_people_fail_closed(self):
        self.assertTrue(any(r.startswith("human origin unproven") for r in self.reasons(dated=None)))
        no_translator = MD.replace("* Translation: Lisa Birkner\n", "")
        self.assertIn("human origin unproven: author or translator missing", self.reasons(dated=no_translator))
        self.assertIn("no item page to check credits and licence", self.reasons(page=None))

    def test_credit_mismatch_is_excluded(self):
        self.assertIn("author or translator differs between source text and item page",
                      self.reasons(page=PAGE.replace("Lisa Birkner", "Someone Else")))
        self.assertIn("author differs from the African Storybook original", self.reasons(asb={**ASB, "authors": ["Zed"]}))

    def test_partial_author_match_and_uncredited_original_translator_are_excluded(self):
        self.assertIn("author differs from the African Storybook original",
                      self.reasons(asb={**ASB, "authors": ["A. Autor", "Second Author"]}))
        self.assertIn("the original's translator is not credited on the item page",
                      self.reasons(asb={**ASB, "translators": ["Someone"]}))
        self.assertEqual(self.reasons(asb={**ASB, "translators": ["A. Autor"]}), [])

    def test_corrupt_text_is_excluded_and_never_repaired(self):
        s, reasons, _ = check(dated=MD.replace("Ende", "gro" + "ß".encode().decode("latin-1")))
        self.assertTrue(any(r.startswith("corrupt text") for r in reasons))
        self.assertIn("Ã", s["pages"][1])

    def test_blocked_caption_is_excluded(self):
        with mock.patch.object(oc.prov, "CAPTIONS", {oc.prov.text_sha("Ende.")}):
            self.assertIn("text matches a blocked caption", self.reasons())


class Output(unittest.TestCase):
    def build(self, out):
        page, (s, _, r) = oc.site_page(PAGE.encode()), check()
        item = oc.book_file("de", "0001", s, {"repo": "r", "commit": "c", "name": "n"}, page, r,
                            st.Tokenizer(st.NullLex(), "de"))
        entry = oc.write_item(item, out)
        catalog = {"format": "polingual-catalog", "version": 1, "items": [entry]}
        (out / "catalog.json").write_text(json.dumps(catalog))
        return catalog, item

    def test_written_catalog_verifies_and_tampering_is_caught(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            catalog, item = self.build(out)
            self.assertEqual(oc.verify(out), [])
            self.assertIn("Lisa Birkner", catalog["items"][0]["credits"]["line"])
            path = out / catalog["items"][0]["file"]
            path.write_bytes(path.read_bytes() + b" ")
            self.assertTrue(oc.verify(out))

    def test_schema_rejects_unknown_human_status_pa_and_bare_zh(self):
        schema = json.loads(oc.SCHEMA.read_text())
        with tempfile.TemporaryDirectory() as d:
            catalog, _ = self.build(Path(d))
        for key, value in (("humanStatus", "unknown"), ("lang", "pa"), ("lang", "zh"), ("bytes", 4_000_001)):
            bad = json.loads(json.dumps(catalog))
            bad["items"][0][key] = value
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(bad, schema)

    def test_oversize_item_is_refused(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(oc, "MAX_BYTES", 10):
            with self.assertRaises(ValueError):
                self.build(Path(d))


class Media(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name)
        page, (s, _, r) = oc.site_page(PAGE.encode()), check()
        self.item = oc.book_file("de", "0001", s, {"repo": "r", "commit": "c", "name": "n"}, page, r,
                                 st.Tokenizer(st.NullLex(), "de"))
        self.right = self.item["rights"]["text"]

    def ref(self, kind, block):
        name = f"media/{kind}-{block}"
        data = name.encode()
        (self.out / "media").mkdir(exist_ok=True)
        (self.out / name).write_bytes(data)
        return {"file": name, "sha256": oc.hashlib.sha256(data).hexdigest(), "bytes": len(data), "type": f"{kind}/x",
                "sourceUrl": f"https://x/{name}", "block": block,
                "match": {"status": "verified", "checkedBy": "Tester", "method": "listened" if kind == "audio" else "viewed"}}

    def full(self):
        i = self.item
        i["titleAudio"] = self.ref("audio", 1)
        for p in i["pages"]:
            p["audio"], p["image"] = self.ref("audio", p["n"] + 1), self.ref("image", p["n"] + 1)
            p["translations"] = {"en": "Human English."}
        i["spokenLanguage"] = "de"
        i["credits"].update(narrators=["Jula Eberth"], illustrators=["I. Maler"])
        i["rights"].update(audio=self.right, image=self.right, translations={"en": self.right})
        return i

    def video(self):
        i = {**self.item, "kind": "video", "pages": [], "spokenLanguage": "de", "captionLanguages": ["de", "en"]}
        ref = self.ref("video", 1)
        i["video"] = {**{k: ref[k] for k in ("file", "sha256", "bytes", "type", "sourceUrl")}, "durationMs": 2000}
        cue = {"startMs": 0, "endMs": 1500, "text": "Hallo!", "tokens": [{"start": 0, "end": 5, "lemma": "hallo"}]}
        i["captions"] = [{"id": "de", "lang": "de", "role": "spoken", "cues": [cue]},
                         {"id": "en", "lang": "en", "role": "translation", "cues": [{**cue, "text": "Hello!"}]}]
        i["rights"] = {"video": self.right, "captions": {"de": self.right, "en": self.right}}
        return i

    def publish(self, item):
        entry = oc.write_item(item, self.out)
        (self.out / "catalog.json").write_text(json.dumps({"format": "polingual-catalog", "version": 1, "items": [entry]}))
        return entry, oc.verify(self.out)

    def test_full_story_with_title_audio_is_valid(self):
        entry, found = self.publish(self.full())
        self.assertEqual((entry["modes"], found), (["read", "listen"], []))

    def test_title_audio_alone_is_valid_and_is_not_listen(self):
        self.item.update(titleAudio=self.ref("audio", 1), spokenLanguage="de")
        self.item["credits"]["narrators"] = ["Jula Eberth"]
        self.item["rights"]["audio"] = self.right
        entry, found = self.publish(self.item)
        self.assertEqual((entry["modes"], found), (["read"], []))

    def test_missing_page_media_stays_absent(self):
        item = self.full()
        del item["pages"][0]["audio"], item["pages"][1]["image"]
        entry, found = self.publish(item)
        self.assertEqual((entry["modes"], found), (["read"], []))

    def test_wrong_page_reuse_missing_file_and_bad_hash_are_caught(self):
        item = self.full()
        item["pages"][1]["image"] = dict(item["pages"][0]["image"])
        found = oc.media_problems(item, self.out)
        self.assertIn("image belongs to another page", found)
        self.assertIn("image file is reused on another page", found)
        item = self.full()
        (self.out / item["pages"][0]["audio"]["file"]).write_bytes(b"x")
        (self.out / item["pages"][1]["audio"]["file"]).unlink()
        self.assertEqual(oc.media_problems(item, self.out), ["audio size or hash", "audio file is missing"])

    def test_media_needs_rights_and_people(self):
        item = self.full()
        del item["rights"]["audio"], item["rights"]["translations"]
        item["credits"].update(narrators=[], illustrators=[])
        found = oc.item_problems(item, self.out)
        for expected in ("audio has no rights record", "translation en has no rights record",
                         "audio has no narrator credit", "image has no illustrator credit"):
            self.assertIn(expected, found)

    def test_schema_refuses_count_matches_word_timing_and_unknown_human_status(self):
        changes = [lambda i: i["pages"][0]["audio"]["match"].update(method="file count"),
                   lambda i: i["pages"][0]["audio"]["match"].update(status="unverified"),
                   lambda i: i["pages"][0]["audio"].update(words=[]),
                   lambda i: i["pages"][0].update(audio={"deviceVoice": True}),
                   lambda i: i["rights"].update(audio={**self.right, "humanStatus": "unknown"}),
                   lambda i: i["rights"].update(audio={**self.right, "license": "CC BY-NC 4.0"}),
                   lambda i: i["rights"].update(audio={**self.right, "people": []})]
        for change in changes:
            item = json.loads(json.dumps(self.full()))
            change(item)
            with self.assertRaises(jsonschema.ValidationError):
                self.publish(item)

    def test_video_keeps_spoken_and_caption_languages_apart(self):
        entry, found = self.publish(self.video())
        self.assertEqual(found, [])
        self.assertEqual((entry["modes"], entry["spokenLanguage"], entry["captionLanguages"]), (["watch"], "de", ["de", "en"]))
        dubbed = self.video()
        dubbed["spokenLanguage"] = "en"
        found = oc.language_problems(dubbed)
        self.assertIn("spoken language differs from item language", found)
        self.assertIn("captions de role does not fit the spoken language", found)

    def test_bad_cues_and_missing_spoken_captions_are_caught(self):
        item = self.video()
        item["captions"] = item["captions"][1:]
        item["captions"][0]["cues"] = [{**item["captions"][0]["cues"][0], "startMs": 1900, "endMs": 2500}]
        found = oc.language_problems(item)
        for expected in ("caption languages differ from tracks", "captions en run past the video",
                         "video has no captions in its spoken language"):
            self.assertIn(expected, found)

    def test_video_without_spoken_language_fails_schema(self):
        item = self.video()
        del item["spokenLanguage"]
        with self.assertRaises(jsonschema.ValidationError):
            self.publish(item)

    def test_english_is_added_only_from_a_cleared_matching_item(self):
        en = json.loads(json.dumps(self.item))
        en.update(id="gsb-en-0001", lang="en")
        items = [self.item, en]
        oc.add_english(items)
        self.assertEqual([p["translations"]["en"] for p in self.item["pages"]], [p["text"] for p in en["pages"]])
        self.assertIn("en", self.item["rights"]["translations"])
        alone = {**en, "id": "gsb-fr-0001", "lang": "fr"}
        oc.add_english([alone])
        self.assertNotIn("translations", alone["pages"][0])


class Fetch(unittest.TestCase):
    def test_retries_are_bounded_and_host_stops_after_failures(self):
        calls = []

        def opener(req, timeout):
            calls.append(req.full_url)
            raise urllib.error.URLError("down")

        host = of.Host(delay=0, opener=opener, sleep=lambda s: None)
        with tempfile.TemporaryDirectory() as d:
            for n in range(of.STOP_AFTER + 3):
                self.assertIsNone(host.get(f"https://x/{n}", Path(d) / str(n)))
        self.assertEqual(len(calls), of.STOP_AFTER * of.TRIES)

    def test_refusal_is_not_retried_and_cache_is_reused(self):
        calls = []

        def opener(req, timeout):
            calls.append(req.full_url)
            raise urllib.error.HTTPError(req.full_url, 403, "no", {}, io.BytesIO())

        host = of.Host(delay=0, opener=opener, sleep=lambda s: None)
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(host.get("https://x/a", Path(d) / "a"))
            (Path(d) / "b").write_text("x")
            self.assertTrue(host.get("https://x/b", Path(d) / "b"))
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()

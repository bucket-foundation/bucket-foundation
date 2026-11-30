import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import catalog_forgeries as forgeries
import catalog_media
import catalog_reader
import mojibake
import open_catalog as oc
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


MP3_FRAME = bytes.fromhex("fffb9000") + bytes(413)
MP3 = MP3_FRAME * 12


def plain_tokens(s):
    words = st.Tokenizer(st.NullLex(), "de")
    return [oc.spans(t, words.tokens(t)) for t in s["pages"]]


def jpeg(n):
    return b"\xff\xd8\xff\xc0\x00\x0b\x08" + struct.pack(">HH", n, n) + b"\x01\x00\x11\x00\xff\xd9"


def publish(out, item):
    entry = oc.write_item(item, out)
    release = {"revision": 1, "withdrawn": []}
    (out / "catalog.json").write_bytes(oc.pretty(oc.assemble([entry], release)))
    return entry, oc.contract_problems(out)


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

    def test_block_without_text_fails_the_item(self):
        shifted = MD.replace("##\nEnde.", "##\n![](x.jpg)\n\n##\nEnde.")
        self.assertIn("a page has no text, so page numbers could shift", check(dated=shifted)[1])

    def test_tokens_must_cover_every_letter_and_fit_the_text(self):
        s = oc.story(MD.encode())
        pages = plain_tokens(s)
        saved = lambda p, key=None: {"gsb-de-0001": {"text": key or oc.text_key(s["pages"]), "pages": p}}
        self.assertEqual(oc.stored_tokens(saved(pages), "de", "0001", s), pages)
        for bad in (saved([pages[0], []]), saved([pages[0][1:], pages[1]]), saved(pages[:1]), saved(pages, "0"), {},
                    saved([pages[0], [{"start": 0, "end": 99, "lemma": "x"}]])):
            self.assertIsNone(oc.stored_tokens(bad, "de", "0001", s))

    def test_page_stats_count_every_token(self):
        tokens = [{"lemma": "a"}, {"lemma": "a"}, {"lemma": "x", "unmapped": True}]
        self.assertEqual(oc.page_stats({"tokens": tokens}), {"tokens": 3, "unmapped": 1, "lemmas": {"a": 2}})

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

    def test_english_original_is_not_covered_by_the_translation_statement(self):
        english = MD.replace("Language: de", "Language: en")
        reasons = self.reasons(md=english, dated=english, lang="en")
        self.assertTrue(any("no rule clears an English original" in r for r in reasons))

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


def run(*args, cwd, day="2018-01-01"):
    env = {**os.environ, "GIT_AUTHOR_DATE": f"{day}T00:00:00Z", "GIT_COMMITTER_DATE": f"{day}T00:00:00Z",
           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "core.hooksPath=/dev/null", *args],
                          cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()


class Fixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src, self.out = self.root / "src", self.root / "out"
        patches = [mock.patch.object(oc.of, "SRC", self.src), mock.patch.object(oc, "OUT", self.out)]
        for name in ("PINS", "REVIEWS", "RELEASE"):
            patches.append(mock.patch.object(oc, name, self.root / f"{name}.json"))
        self.repo("global-asp", {"README.md": "x"})
        self.repo("sbc-source", {"de/0001_ein-mann.md": MD})
        process = self.repo("guidelines-process", {"README.md": oc.PROCESS_TEXT})
        patches.append(mock.patch.object(oc, "PROCESS_COMMIT", process))
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        images = "".join(f'<div id="text0{n}" class="c">\n<div class="d"><img class="img-responsive" src="/images/0{n}.jpg"></div></div>'
                         for n in (1, 2, 3))
        row = "0001 | x | **I. Maler** | [BY](https://creativecommons.org/licenses/by/4.0/)\n"
        self.put("site/sbc/de/0001.html", images + PAGE)
        self.put("evidence/gsn-imagebank.md", row)
        self.put("evidence/gsn-audio.md", row)
        self.put("evidence/storybookscanada-faq.html", oc.SITE_TEXT)
        self.put("open-stories/asb/918.html",
                 '<div class="bookcover_author"><span class="backcover_bold">Author - </span> A. Autor</div>'
                 '<div class="backcover_copyright">x<br>Creative Commons: Attribution 4.0</div>')
        s = oc.story(MD.encode())
        self.put("tokens.json", json.dumps({"gsb-de-0001": {"text": oc.text_key(s["pages"]), "pages": plain_tokens(s)}}))
        self.approved = {}
        approval = mock.patch.object(oc, "APPROVED", self.approved, create=True)
        approval.start()
        self.addCleanup(approval.stop)
        self.reviews = {"reviewers": {}, "media": []}
        self.release = {"revision": 3, "publishedRevision": 2, "publishedIds": [], "withdrawn": ["old"]}
        self.save()

    def repo(self, name, files):
        d = self.src / "git" / name
        d.mkdir(parents=True)
        run("init", "-q", cwd=d)
        for path, text in files.items():
            (d / path).parent.mkdir(exist_ok=True)
            (d / path).write_text(text, encoding="utf-8")
        run("add", ".", cwd=d)
        run("commit", "-qm", "x", cwd=d)
        return run("rev-parse", "HEAD", cwd=d)

    def put(self, name, data):
        path = self.src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode())

    def save(self, approve=True):
        oc.REVIEWS.write_text(json.dumps(self.reviews))
        oc.RELEASE.write_text(json.dumps(self.release))
        oc.PINS.write_bytes(oc.pretty(oc.make_pins()))
        if approve:
            self.approve()

    def approve(self):
        for name, path in (("pins", oc.PINS), ("reviews", oc.REVIEWS), ("release", oc.RELEASE)):
            self.approved[name] = oc.sha256(path.read_bytes())

    def picture(self, data=None, receipt={}, **kw):
        data = data or jpeg(400)
        digest = oc.sha256(data)
        for old in (self.src / "media").glob("*"):
            old.unlink()
        self.put(f"media/{digest}.jpg", data)
        url = kw.pop("url", "https://www.storybookscanada.ca/images/02.jpg")
        if receipt is not None:
            self.put(f"media/{digest}.jpg.receipt.json", json.dumps(
                {"url": url, "finalUrl": url, "status": 200, "sha256": digest, "fetchedAt": "2026-01-02T03:04:05+00:00", **receipt}))
        self.reviews["media"] = [{"item": "gsb-de-0001", "kind": "image", "block": 2, "sha256": digest,
                                  "reviewer": "r1", "method": "viewed", **kw}]
        self.save()
        return self.write()

    def write(self):
        import shutil
        shutil.rmtree(self.out, ignore_errors=True)
        files, entries, excluded, _ = oc.expected_files()
        for name, data in files.items():
            (self.out / name).parent.mkdir(parents=True, exist_ok=True)
            (self.out / name).write_bytes(data)
        return entries, excluded


class Pinned(Fixture):
    def test_derived_catalog_passes_and_is_attested(self):
        entries, _ = self.write()
        self.assertEqual(oc.verify(self.out), [])
        catalog = json.loads((self.out / "catalog.json").read_text())
        item = json.loads((self.out / entries[0]["file"]).read_text())
        self.assertEqual((entries[0]["humanStatus"], item["rights"]["text"]["humanStatus"]), ("attested", "attested"))
        self.assertEqual([e["kind"] for e in item["rights"]["text"]["humanEvidence"]],
                         ["dated-text", "dated-statement", "statement"])
        self.assertEqual((catalog["revision"], catalog["withdrawn"], len(catalog["languages"])), (3, ["old"], 29))
        self.assertEqual(entries[0]["pageStats"], [oc.page_stats(p) for p in item["pages"]])

    def test_every_forgery_is_refused_by_the_source_comparison(self):
        for name, change in forgeries.FORGERIES.items():
            with self.subTest(name):
                self.write()
                forgeries.forge(self.out, change)
                self.assertTrue(any("pinned sources" in p for p in oc.derived_problems(self.out)), name)
                self.assertTrue(oc.verify(self.out))

    def test_forged_lemma_stats_revision_extra_and_missing_files_are_refused(self):
        def top(**kw):
            path = self.out / "catalog.json"
            path.write_bytes(oc.pretty({**json.loads(path.read_text()), **kw}))

        cases = {
            "lemma": lambda: forgeries.forge(self.out, lambda i, e, o: i["pages"][0]["tokens"][0].update(lemma="forged")),
            "stats": lambda: forgeries.forge(self.out, lambda i, e, o: e["pageStats"][0].update(unmapped=0)),
            "revision": lambda: top(revision=9),
            "withdrawn": lambda: top(withdrawn=[]),
            "no items": lambda: top(items=[]),
            "extra": lambda: (self.out / "items/de/extra.json").write_text("{}"),
        }
        for name, change in cases.items():
            with self.subTest(name):
                self.write()
                change()
                self.assertTrue(oc.derived_problems(self.out))

    def test_changed_snapshot_is_refused_until_repinned(self):
        self.write()
        for name in ("site/sbc/de/0001.html", "evidence/gsn-audio.md", "open-stories/asb/918.html", "tokens.json",
                     "evidence/storybookscanada-faq.html"):
            with self.subTest(name):
                raw = (self.src / name).read_bytes()
                self.put(name, raw + b" ")
                self.assertIn("differs from its pin", oc.derived_problems(self.out)[0])
                self.put(name, raw)
        pins = json.loads(oc.PINS.read_text())
        pins["trees"]["sbc-source dated"]["sha256"] = "0" * 64
        oc.PINS.write_text(json.dumps(pins))
        self.approve()
        self.assertIn("differs from its pin", oc.derived_problems(self.out)[0])

    def test_unpinned_page_is_not_used(self):
        pins = json.loads(oc.PINS.read_text())
        del pins["files"]["site/sbc/de/0001.html"]
        oc.PINS.write_text(json.dumps(pins))
        self.approve()
        self.assertEqual(self.write()[0], [])

    def test_late_text_or_missing_statement_is_refused(self):
        d = self.src / "git/sbc-source"
        run("commit", "-q", "--allow-empty", "-m", "late", cwd=d, day="2019-01-01")
        pins = json.loads(oc.PINS.read_text())
        pins["trees"]["sbc-source dated"]["commit"] = run("rev-parse", "HEAD", cwd=d)
        oc.PINS.write_text(json.dumps(pins))
        self.approve()
        with self.assertRaisesRegex(oc.SnapshotError, "later than"):
            oc.expected_files()
        self.put("evidence/storybookscanada-faq.html", "nothing")
        self.save()
        with self.assertRaisesRegex(oc.SnapshotError, "statement is missing"):
            oc.expected_files()

    def test_release_rules(self):
        good = self.release
        self.assertEqual(oc.release_problems(good, {"a"}), [])
        for change in ({"revision": 2}, {"withdrawn": ["b", "a"]}, {"withdrawn": ["a"]}, {"publishedIds": ["gone"]}):
            self.assertTrue(oc.release_problems({**good, **change}, {"a"}), change)
        self.assertEqual(oc.release_problems({**good, "publishedIds": ["gone"], "withdrawn": ["gone"]}, {"a"}), [])

    def test_media_without_a_registered_reviewer_never_clears(self):
        entries, excluded = self.picture()
        item = json.loads((self.out / entries[0]["file"]).read_text())
        self.assertNotIn("image", item["pages"][0])
        self.assertIn("no reviewer in the registry", excluded[-1]["reasons"])
        self.assertFalse((self.out / "media").exists())

    def test_registered_image_review_is_derived_from_pinned_facts(self):
        self.reviews["reviewers"] = {"r1": {"name": "Test Reviewer", "languages": ["de"]}}
        entries, _ = self.picture()
        item = json.loads((self.out / entries[0]["file"]).read_text())
        self.assertEqual(item["pages"][0]["image"]["sourceUrl"], "https://www.storybookscanada.ca/images/02.jpg")
        self.assertEqual((item["credits"]["illustrators"], item["rights"]["image"]["people"]), (["I. Maler"], ["I. Maler"]))
        self.assertEqual(oc.verify(self.out), [])
        for bad, reason in (({"method": "listened"}, "method"), ({"block": 9}, "block"), ({"kind": "video"}, "no rule"),
                            ({"sha256": "0" * 64}, "pinned snapshot")):
            self.assertIn(reason, " ".join(self.picture(**bad)[1][-1]["reasons"]))

    def test_audio_needs_a_speaker_and_a_dated_statement(self):
        digest = oc.sha256(MP3)
        self.put(f"media/{digest}.mp3", MP3)
        self.reviews = {"reviewers": {"r1": {"name": "Test Reviewer", "languages": ["fr"]}}, "media": [
            {"item": "gsb-de-0001", "kind": "audio", "block": 2, "sha256": digest, "reviewer": "r1", "method": "listened",
             "durationMs": catalog_media.mp3_duration_ms(MP3)}]}
        self.save()
        reasons = self.write()[1][-1]["reasons"]
        self.assertIn("the reviewer is not registered for this language", reasons)
        self.assertIn("no dated source statement covers this recording", reasons)

    def test_image_from_another_host_or_illustrator_is_refused(self):
        self.reviews["reviewers"] = {"r1": {"name": "Test Reviewer", "languages": ["de"]}}
        page = (self.src / "site/sbc/de/0001.html").read_text()
        self.put("site/sbc/de/0001.html", page.replace("/images/02.jpg", "https://evil.example/02.jpg"))
        self.assertIn("the file is on a host this source does not use", self.picture()[1][-1]["reasons"])
        self.put("site/sbc/de/0001.html", page.replace("I. Maler", "Someone"))
        self.assertIn("the illustrator differs between sources", self.picture()[1][-1]["reasons"])


class RoundTwo(Fixture):
    def test_changed_source_with_a_matching_pin_is_refused(self):
        self.write()
        for name, old, new in (("site/sbc/de/0001.html", "Level 2", "Level 4"), ("evidence/gsn-audio.md", "| x |", "| y |"),
                               ("tokens.json", '"lemma": "Komm"', '"lemma": "forged"')):
            with self.subTest(name):
                raw = (self.src / name).read_bytes()
                changed = raw.replace(old.encode(), new.encode())
                self.assertNotEqual(raw, changed)
                self.put(name, changed)
                self.save(approve=False)
                with self.assertRaisesRegex(oc.SnapshotError, "approved"):
                    self.write()
                self.assertIn("approved", oc.derived_problems(self.out)[0])
                self.put(name, raw)
                self.save()
                self.write()

    def test_invented_reviewer_picture_and_pin_are_refused_without_code_approval(self):
        self.picture()
        self.reviews["reviewers"] = {"r1": {"name": "Invented", "languages": ["de"]}}
        self.save(approve=False)
        with self.assertRaisesRegex(oc.SnapshotError, "approved"):
            self.write()

    def test_release_edit_is_refused_without_code_approval(self):
        self.release["withdrawn"] = []
        self.save(approve=False)
        with self.assertRaisesRegex(oc.SnapshotError, "approved"):
            self.write()

    def test_tiny_picture_is_refused_even_when_approved(self):
        self.reviews["reviewers"] = {"r1": {"name": "Test Reviewer", "languages": ["de"]}}
        _, excluded = self.picture(jpeg(1))
        self.assertIn("image bytes are not a supported picture", excluded[-1]["reasons"])

    def test_picture_needs_a_receipt_for_its_exact_source(self):
        self.reviews["reviewers"] = {"r1": {"name": "Test Reviewer", "languages": ["de"]}}
        for change in ({"url": "https://www.storybookscanada.ca/images/03.jpg"}, {"finalUrl": "https://evil.example/x"},
                       {"status": 404}, {"sha256": "0" * 64}, {"fetchedAt": "soon"}, {"fetchedAt": None}, None):
            with self.subTest(change):
                _, excluded = self.picture(receipt=change)
                self.assertIn("no receipt ties these bytes to the item page's file", excluded[-1]["reasons"])

    def test_pin_command_cannot_approve_itself(self):
        before = dict(self.approved)
        self.put("evidence/gsn-audio.md", "changed")
        oc.main(["pin"])
        self.assertEqual(self.approved, before)
        with self.assertRaisesRegex(oc.SnapshotError, "approved"):
            oc.expected_files()

    def test_repo_hashes_match_the_reviewed_code(self):
        import catalog_approved
        here = Path(oc.__file__).resolve().parent
        self.assertEqual({n: oc.sha256((here / f"catalog_{n}.json").read_bytes()) for n in ("pins", "reviews", "release")},
                         catalog_approved.APPROVED)

    def english_source(self):
        english = MD.replace("* Translation: Lisa Birkner\n", "").replace("Language: de", "Language: en")
        d = self.src / "git/sbc-source"
        (d / "en").mkdir()
        (d / "en/0001_ein-mann.md").write_text(english, encoding="utf-8")
        run("add", ".", cwd=d)
        run("commit", "-qm", "en", cwd=d)
        page = (self.src / "site/sbc/de/0001.html").read_text()
        self.put("site/sbc/en/0001.html",
                 page.replace('<h5><span class="colophon-heading">Translated by:</span> Lisa Birkner</h5>\n', ""))
        s = oc.story(english.encode())
        store = json.loads((self.src / "tokens.json").read_text())
        store["gsb-en-0001"] = {"text": oc.text_key(s["pages"]), "pages": plain_tokens(s)}
        self.put("tokens.json", json.dumps(store))

    def test_no_evidence_file_clears_an_english_original_even_when_approved(self):
        self.english_source()
        for name in ("book.html", "event.html", "commits.json", "text.md"):
            self.put(f"originals/0001/{name}", '{"dateModified": "2017-01-01"} Each team wrote a biography.')
        self.save()
        entries, excluded = self.write()
        self.assertEqual([e["id"] for e in entries], ["gsb-de-0001"])
        reasons = {e["id"]: e["reasons"] for e in excluded}["gsb-en-0001"]
        self.assertIn("human origin unproven: no rule clears an English original", reasons)
        self.assertFalse(hasattr(oc, "ORIGINALS"))

    def test_english_item_and_translation_added_back_are_refused_by_both_checks(self):
        def english(i, e, o):
            i.update(id="gsb-en-0001", lang="en")
            e.update(id="gsb-en-0001", lang="en")
            (o / "items/en").mkdir(parents=True, exist_ok=True)

        def translation(i, e, o):
            i["rights"]["translations"] = {"en": json.loads(json.dumps(i["rights"]["text"]))}
            for p in i["pages"]:
                p["translations"] = {"en": "Added back."}

        for change, reason in ((english, "no rule clears an English original"), (translation, "no rule clears a translation")):
            with self.subTest(reason):
                self.write()
                forgeries.forge(self.out, change)
                self.assertTrue(any("pinned sources" in p for p in oc.derived_problems(self.out)))
                self.assertTrue(any(reason in p for p in oc.contract_problems(self.out)))

    def test_stray_files_and_links_anywhere_are_refused(self):
        for name in ("stray.txt", "excluded.json", "other/x.json", "items/x"):
            with self.subTest(name):
                self.write()
                (self.out / name).parent.mkdir(exist_ok=True)
                (self.out / name).write_text("{}")
                self.assertIn(f"{name}: not derived from the pinned sources", oc.derived_problems(self.out))
        self.write()
        (self.out / "link").symlink_to(self.root)
        self.assertIn("link: not derived from the pinned sources", oc.derived_problems(self.out))

    def test_boolean_revisions_are_refused(self):
        for change in ({"revision": True, "publishedRevision": 0}, {"publishedRevision": False}, {"revision": 3.0}):
            self.assertIn("revision is not a whole number", oc.release_problems({**self.release, **change}, set()))
        self.write()
        path = self.out / "catalog.json"
        path.write_bytes(path.read_bytes().replace(b'"revision": 3', b'"revision": true'))
        self.assertTrue(oc.derived_problems(self.out))

    def test_edge_punctuation_stays_outside_tokens(self):
        cases = {"family's": [("family'", "family", False), ("s", "s", False)], "l’eau": [("l’", "le", False), ("eau", "eau", False)],
                 "Wangari's": [("Wangari'", "Wangari'", True), ("s", "s", False)], "-x-": [("-x-", "-x-", True)],
                 "grand-mère": [("grand-mère", "grand-mère", False)], "😀 don't'": [("don't'", "don't", False)]}
        want = {"family's": ["family", "s"], "l’eau": ["l", "eau"], "Wangari's": ["Wangari", "s"], "-x-": ["x"],
                "grand-mère": ["grand-mère"], "😀 don't'": ["don't"]}
        for text, words in cases.items():
            spans = oc.spans(text, [{"surface": w, "lemma": m, **({"unmapped": True} if u else {})} for w, m, u in words])
            store = {"gsb-de-1": {"text": oc.text_key([text]), "pages": [spans]}}
            got = oc.stored_tokens(store, "de", "1", {"pages": [text]})[0]
            raw = text.encode("utf-16-le")
            self.assertEqual([raw[t["start"] * 2:t["end"] * 2].decode("utf-16-le") for t in got], want[text])
            self.assertEqual([t["lemma"] for t in got], [m.strip("'-") if u else m for _, m, u in words])


class Vectors(unittest.TestCase):
    DATA = Path(oc.__file__).resolve().parent.parent / "src/lib/input/catalog-vectors.json"

    def test_shared_catalog_vectors(self):
        cases = json.loads(self.DATA.read_text(encoding="utf-8"))["catalogs"]
        self.assertGreaterEqual(len(cases), 20)
        for case in cases:
            with self.subTest(case["name"]):
                args = (json.dumps(case["catalog"]), case["lastRevision"], frozenset(case["features"]))
                if case["expect"].get("rejected"):
                    with self.assertRaises(catalog_reader.CatalogRejected):
                        catalog_reader.read(*args)
                else:
                    kept, skipped = catalog_reader.read(*args)
                    self.assertEqual(([e["id"] for e in kept["items"]], skipped),
                                     (case["expect"]["kept"], case["expect"]["skipped"]))

    def test_shared_item_vectors(self):
        cases = json.loads(self.DATA.read_text(encoding="utf-8"))["items"]
        self.assertGreaterEqual(len(cases), 15)
        for case in cases:
            with self.subTest(case["name"]):
                if case["opens"]:
                    self.assertEqual(catalog_reader.read_item(case["entry"], case["body"].encode())["id"], case["entry"]["id"])
                else:
                    with self.assertRaises(catalog_reader.ItemRejected):
                        catalog_reader.read_item(case["entry"], case["body"].encode())


class Bytes(unittest.TestCase):
    def test_real_headers_pass_and_fakes_fail(self):
        ms = catalog_media.mp3_duration_ms(MP3)
        self.assertEqual(ms, 313)
        self.assertEqual(catalog_media.problems("audio", "audio/mpeg", MP3, ms), [])
        self.assertTrue(catalog_media.problems("audio", "audio/mpeg", MP3, ms + 1000))
        self.assertEqual(catalog_media.problems("image", "image/jpeg", jpeg(400)), [])
        for kind, media_type, data in (("audio", "audio/mpeg", b"not audio"), ("audio", "audio/mpeg", MP3_FRAME[:100]),
                                       ("audio", "audio/mpeg", MP3 + b"junk"), ("image", "image/png", b"\x89PNG\r"),
                                       ("image", "image/jpeg", b"\xff\xd8\xff\xff\xd9"), ("video", "video/mp4", b"x")):
            self.assertTrue(catalog_media.problems(kind, media_type, data), data[:20])
        self.assertIn("size cap", catalog_media.problems("image", "image/jpeg", bytes(500_001))[0])


class Reader(unittest.TestCase):
    def setUp(self):
        page, (s, _, r) = oc.site_page(PAGE.encode()), check()
        item = oc.book_file("de", "0001", s, {"repo": "r", "commit": "c", "name": "n"}, page, r, plain_tokens(s))
        self.entry = oc.encode_item(item)[0]
        self.catalog = oc.assemble([self.entry], {"revision": 5, "withdrawn": []})

    def read(self, **kw):
        kept, skipped = catalog_reader.read(json.dumps({**self.catalog, **kw}), last_revision=5)
        return [e["id"] for e in kept["items"]], skipped

    def test_unknown_fields_are_ignored(self):
        new = {**self.entry, "extra": {"a": 1}, "credits": {**self.entry["credits"], "x": 1}}
        self.assertEqual(self.read(items=[new], future=True), ([self.entry["id"]], []))

    def test_unknown_feature_mode_status_kind_and_bad_items_are_skipped_alone(self):
        for change in ({"requires": ["holograms"]}, {"modes": ["smell"]}, {"humanStatus": "certified"}, {"kind": "game"},
                       {"bytes": -1}, {"license": "CC BY-NC 4.0"}, {"license": "CC BY-ND 4.0"}, {"license": "CC BY-SA 4.0"},
                       {"license": "all rights reserved"}, {"license": "CC BY 9.9"}, {"source": "new-source"},
                       {"source": "librivox"}, {"sourceBeta": False}, {"kind": "article", "pages": 0, "pageStats": []},
                       {"pages": 9}, {"modes": ["read", "watch"]}, {"modes": ["listen"]}, {"file": "items/de/../../x.0123456789ab.json"}, {"sha256": 5}):
            bad = {**self.entry, "id": "bad", **change}
            self.assertEqual(self.read(items=[bad, None, self.entry]), ([self.entry["id"]], ["bad", None]), change)

    def test_withdrawn_and_duplicate_items_are_skipped(self):
        self.assertEqual(self.read(withdrawn=[self.entry["id"]])[0], [])
        self.assertEqual(len(self.read(items=[self.entry, self.entry])[0]), 1)

    def test_empty_stop_catalog_is_accepted(self):
        self.assertEqual(self.read(items=[], revision=6), ([], []))

    def test_unknown_version_older_revision_and_bad_shape_are_rejected(self):
        for change in ({"version": 2}, {"revision": 4}, {"revision": "6"}, {"withdrawn": "x"}, {"items": {}}, {"format": "x"}):
            with self.assertRaises(catalog_reader.CatalogRejected):
                self.read(**change)
        for raw in ("", "[]", "{"):
            with self.assertRaises(catalog_reader.CatalogRejected):
                catalog_reader.read(raw)


class Output(unittest.TestCase):
    def test_registry_is_the_29_learner_languages(self):
        sample = Path(oc.__file__).resolve().parent.parent / "public/input/sample"
        self.assertEqual(sorted(oc.LANGS), sorted(p.stem for p in sample.glob("*.json")))
        entries = [{"lang": "de", "modes": ["read"]}] * oc.BETA_BELOW
        rows = {r["lang"]: r for r in oc.languages(entries)}
        self.assertEqual(len(rows), 29)
        self.assertEqual((rows["de"]["beta"]["read"], rows["de"]["beta"]["listen"], rows["th"]["counts"]["read"]), (False, True, 0))

    def test_oversize_item_is_refused(self):
        page, (s, _, r) = oc.site_page(PAGE.encode()), check()
        item = oc.book_file("de", "0001", s, {"repo": "r", "commit": "c", "name": "n"}, page, r, plain_tokens(s))
        with mock.patch.object(oc, "MAX_BYTES", 10), self.assertRaises(ValueError):
            oc.encode_item(item)

    def test_media_paths_cannot_leave_the_folder(self):
        schema = json.loads(oc.SCHEMA.read_text())
        for kind in ("image", "audio", "video"):
            pattern = schema["$defs"][kind]["properties"]["file"]["pattern"]
            self.assertNotRegex("media/../x.jpg", pattern)
            self.assertNotRegex("media/" + "a" * 64 + "/../x.mp3", pattern)

    def test_repo_registries_hold_no_invented_reviewer(self):
        self.assertEqual(json.loads(oc.REVIEWS.read_text()), {"reviewers": {}, "media": []})


class Media(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name)
        page, (s, _, r) = oc.site_page(PAGE.encode()), check()
        self.item = oc.book_file("de", "0001", s, {"repo": "r", "commit": "c", "name": "n"}, page, r,
                                 plain_tokens(s))
        self.right = self.item["rights"]["text"]
        self.reviewed = {**self.right, "humanStatus": "reviewed", "reviewer": "Tester"}

    def ref(self, kind, block):
        data = {"image": jpeg(block + 400), "audio": MP3 + MP3_FRAME * block, "video": b"video"}[kind]
        digest = oc.sha256(data)
        name = f"media/{digest}.{ {'image': 'jpg', 'audio': 'mp3', 'video': 'mp4'}[kind] }"
        (self.out / "media").mkdir(exist_ok=True)
        (self.out / name).write_bytes(data)
        ref = {"file": name, "sha256": digest, "bytes": len(data),
               "type": {"image": "image/jpeg", "audio": "audio/mpeg", "video": "video/mp4"}[kind],
               "sourceUrl": f"https://x/{name}", "block": block,
               "match": {"status": "verified", "checkedBy": "Tester", "method": "listened" if kind == "audio" else "viewed"}}
        return {**ref, "durationMs": catalog_media.mp3_duration_ms(data)} if kind == "audio" else ref

    def full(self):
        i = self.item
        i["titleAudio"] = self.ref("audio", 1)
        for p in i["pages"]:
            p["audio"], p["image"] = self.ref("audio", p["n"] + 1), self.ref("image", p["n"] + 1)
        i["spokenLanguage"] = "de"
        i["credits"].update(narrators=["Jula Eberth"], illustrators=["I. Maler"])
        i["rights"].update(audio=self.reviewed, image=self.reviewed)
        return i

    def video(self):
        i = {**self.item, "kind": "video", "pages": [], "spokenLanguage": "de", "captionLanguages": ["de", "en"]}
        ref = self.ref("video", 1)
        i["video"] = {**{k: ref[k] for k in ("file", "sha256", "bytes", "type", "sourceUrl")}, "durationMs": 2000}
        cue = {"startMs": 0, "endMs": 1500, "text": "Hallo!", "tokens": [{"start": 0, "end": 5, "lemma": "hallo"}]}
        i["captions"] = [{"id": "de", "lang": "de", "role": "spoken", "cues": [cue]},
                         {"id": "en", "lang": "en", "role": "translation", "cues": [{**cue, "text": "Hello!"}]}]
        i["rights"] = {"video": self.reviewed, "captions": {"de": self.right, "en": self.right}}
        return i

    def publish(self, item):
        return publish(self.out, item)

    def test_full_story_with_title_audio_is_valid(self):
        entry, found = self.publish(self.full())
        self.assertEqual((entry["modes"], found), (["read", "listen"], []))

    def test_title_audio_alone_is_valid_and_is_not_listen(self):
        self.item.update(titleAudio=self.ref("audio", 1), spokenLanguage="de")
        self.item["credits"]["narrators"] = ["Jula Eberth"]
        self.item["rights"]["audio"] = self.reviewed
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
        self.assertEqual(oc.media_problems(item, self.out), ["audio bytes are not a supported recording", "audio size or hash", "audio file is missing"])

    def test_media_needs_rights_and_people(self):
        item = self.full()
        del item["rights"]["audio"]
        item["pages"][0]["translations"] = {"en": "Added."}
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
            self.assertTrue(any("schema" in p for p in self.publish(item)[1]))

    def test_video_keeps_spoken_and_caption_languages_apart(self):
        entry, found = self.publish(self.video())
        self.assertEqual([p.split(": ")[1] for p in found], ["no check exists for this media kind"])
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
        self.assertTrue(any("schema" in p for p in self.publish(item)[1]))

    def test_audio_must_be_reviewed(self):
        item = self.full()
        item["rights"]["audio"] = self.right
        self.assertIn("audio is not reviewed", oc.media_problems(item, self.out))


if __name__ == "__main__":
    unittest.main()

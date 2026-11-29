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
        self.assertTrue(any("no dated evidence for this original" in r for r in reasons))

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

    def save(self):
        oc.REVIEWS.write_text(json.dumps(self.reviews))
        oc.RELEASE.write_text(json.dumps(self.release))
        oc.PINS.write_bytes(oc.pretty(oc.make_pins()))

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
        self.assertIn("differs from its pin", oc.derived_problems(self.out)[0])

    def test_unpinned_page_is_not_used(self):
        pins = json.loads(oc.PINS.read_text())
        del pins["files"]["site/sbc/de/0001.html"]
        oc.PINS.write_text(json.dumps(pins))
        self.assertEqual(self.write()[0], [])

    def test_late_text_or_missing_statement_is_refused(self):
        d = self.src / "git/sbc-source"
        run("commit", "-q", "--allow-empty", "-m", "late", cwd=d, day="2019-01-01")
        pins = json.loads(oc.PINS.read_text())
        pins["trees"]["sbc-source dated"]["commit"] = run("rev-parse", "HEAD", cwd=d)
        oc.PINS.write_text(json.dumps(pins))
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

    def image(self, **kw):
        data = jpeg(8)
        digest = oc.sha256(data)
        self.put(f"media/{digest}.jpg", data)
        self.reviews["media"] = [{"item": "gsb-de-0001", "kind": "image", "block": 2, "sha256": digest,
                                  "reviewer": "r1", "method": "viewed", **kw}]
        self.save()
        return self.write()

    def test_media_without_a_registered_reviewer_never_clears(self):
        entries, excluded = self.image()
        item = json.loads((self.out / entries[0]["file"]).read_text())
        self.assertNotIn("image", item["pages"][0])
        self.assertIn("no reviewer in the registry", excluded[-1]["reasons"])
        self.assertFalse((self.out / "media").exists())

    def test_registered_image_review_is_derived_from_pinned_facts(self):
        self.reviews["reviewers"] = {"r1": {"name": "Test Reviewer", "languages": ["de"]}}
        entries, _ = self.image()
        item = json.loads((self.out / entries[0]["file"]).read_text())
        self.assertEqual(item["pages"][0]["image"]["sourceUrl"], "https://www.storybookscanada.ca/images/02.jpg")
        self.assertEqual((item["credits"]["illustrators"], item["rights"]["image"]["people"]), (["I. Maler"], ["I. Maler"]))
        self.assertEqual(oc.verify(self.out), [])
        for bad, reason in (({"method": "listened"}, "method"), ({"block": 9}, "block"), ({"kind": "video"}, "no rule"),
                            ({"sha256": "0" * 64}, "pinned snapshot")):
            self.assertIn(reason, " ".join(self.image(**bad)[1][-1]["reasons"]))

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
        self.assertIn("the file is on a host this source does not use", self.image()[1][-1]["reasons"])
        self.put("site/sbc/de/0001.html", page.replace("I. Maler", "Someone"))
        self.assertIn("the illustrator differs between sources", self.image()[1][-1]["reasons"])


def ld(*items):
    return "".join(f'<script type="application/ld+json">{json.dumps(i)}</script>' for i in items)


class Original(Fixture):
    BOOK, EVENT = "https://bookdash.org/books/x/", "https://bookdash.org/events/y/"
    COMMIT = "a" * 40

    def setUp(self):
        super().setUp()
        self.english = MD.replace("* Translation: Lisa Birkner\n", "").replace("Language: de", "Language: en")
        d = self.src / "git/sbc-source"
        (d / "en").mkdir()
        (d / "en/0001_ein-mann.md").write_text(self.english, encoding="utf-8")
        run("add", ".", cwd=d)
        run("commit", "-qm", "en", cwd=d)
        page = (self.src / "site/sbc/de/0001.html").read_text()
        line = '<h5><span class="colophon-heading">Translated by:</span> Lisa Birkner</h5>\n'
        self.assertIn(line, page)
        self.put("site/sbc/en/0001.html", page.replace(line, ""))
        s = oc.story(self.english.encode())
        store = json.loads((self.src / "tokens.json").read_text())
        store["gsb-en-0001"] = {"text": oc.text_key(s["pages"]), "pages": plain_tokens(s)}
        self.put("tokens.json", json.dumps(store))
        self.rule = {"book": self.BOOK, "event": self.EVENT, "statement": "Each team wrote a story",
                     "repo": "bookdash/books", "path": "x/en/index.md", "commit": self.COMMIT}
        self.book = {"@type": "Book", "url": self.BOOK, "inLanguage": "en", "author": [{"name": "A. Autor"}],
                     "license": "https://creativecommons.org/licenses/by/4.0/", "publisher": {"name": "Book Dash"}}
        self.page = {"@graph": [{"@type": "WebPage", "url": self.EVENT, "dateModified": "2020-12-17T17:04:01+00:00"}]}
        self.commits = [{"sha": self.COMMIT, "commit": {"committer": {"date": "2016-06-10T00:00:00Z"}}},
                        {"sha": "b" * 40, "commit": {"committer": {"date": "2016-01-01T00:00:00Z"}}}]
        self.text = "---\ntitle: Ein Mann\n---\n# Ein Mann\n![a](1.jpg)\nSie sagte: „Komm!“\n\nEr kam.\n![b](2.jpg)\nEnde.\n"
        self.book_link = f'<a href="{self.EVENT}">event</a>'
        self.event_body = f'<p>Each team wrote a story.</p><a href="{self.BOOK}">book</a>'
        p = mock.patch.object(oc, "ORIGINALS", {"0001": self.rule})
        p.start()
        self.addCleanup(p.stop)

    def built(self):
        self.put("originals/0001/book.html", ld(self.book) + self.book_link)
        self.put("originals/0001/event.html", ld(self.page) + self.event_body)
        self.put("originals/0001/commits.json", json.dumps(self.commits))
        self.put("originals/0001/text.md", self.text)
        self.save()
        entries, excluded = self.write()
        items = {e["lang"]: json.loads((self.out / e["file"]).read_text()) for e in entries}
        return items, {e["id"]: e["reasons"] for e in excluded}

    def test_complete_evidence_attests_the_original_and_its_matching_translation(self):
        items, _ = self.built()
        right = items["en"]["rights"]["text"]
        self.assertEqual([e["kind"] for e in right["humanEvidence"]],
                         ["dated-text", "dated-text", "dated-statement", "statement"])
        self.assertEqual([e.get("date") for e in right["humanEvidence"]], ["2018-11-28", "2016-06-10", "2020-12-17", None])
        self.assertNotIn(oc.PROCESS_TEXT, json.dumps(right))
        self.assertEqual(right["licenseChecks"]["publisher"], "BY 4.0")
        self.assertEqual(items["de"]["rights"]["translations"]["en"], right)
        self.assertEqual([p["translations"]["en"] for p in items["de"]["pages"]], [p["text"] for p in items["en"]["pages"]])
        self.assertIn("English text:", items["de"]["credits"]["line"])
        self.assertEqual(oc.verify(self.out), [])

    def refused(self, reason, **changes):
        for key, value in changes.items():
            setattr(self, key, value)
        items, reasons = self.built()
        self.assertNotIn("en", items)
        self.assertNotIn("translations", items["de"]["rights"])
        self.assertIn(reason, " ".join(reasons["gsb-en-0001"]))

    def test_wrong_author_language_book_publisher_or_licence_is_refused(self):
        good = dict(self.book)
        for change, reason in (({"author": [{"name": "Someone"}]}, "writer"), ({"author": []}, "writer"),
                               ({"author": [{"name": "A. Autor"}, {"name": "B"}]}, "writer"), ({"inLanguage": "af"}, "book record"),
                               ({"url": self.EVENT}, "book record"), ({"publisher": {"name": "Other"}}, "book record"),
                               ({"license": "https://creativecommons.org/licenses/by/3.0/"}, "conflict"),
                               ({"license": "https://creativecommons.org/licenses/by-nc/4.0/"}, "conflict"),
                               ({"license": None}, "unverified")):
            with self.subTest(change):
                self.refused(reason, book={**good, **change})

    def test_event_must_state_human_writing_and_link_both_ways(self):
        body, link = self.event_body, self.book_link
        for changes in ({"event_body": body.replace("wrote", "made")}, {"event_body": body.replace(self.BOOK, "x")},
                        {"event_body": f"<!-- {body} -->"}, {"event_body": f"<script>{body}</script>"},
                        {"book_link": ""}, {"book_link": f"<!-- {link} -->"}):
            with self.subTest(changes):
                self.refused("event", **{"event_body": body, "book_link": link, **changes})

    def test_undated_late_or_forged_dates_are_refused(self):
        for date in (None, "", "soon", "2022-12-01T00:00:00+00:00", "2015-01-01T00:00:00+00:00", "2020-99-99T00:00:00+00:00"):
            with self.subTest(date):
                self.refused("date", page={"@graph": [{"@type": "WebPage", "url": self.EVENT, "dateModified": date}]})
        self.refused("date", page={"@graph": [{"@type": "WebPage", "url": self.BOOK, "dateModified": "2020-12-17"}]})

    def test_text_history_must_match_the_pinned_commit(self):
        late = [{"sha": "c" * 40, "commit": {"committer": {"date": "2021-01-01T00:00:00Z"}}}]
        for commits in ([], late + self.commits, self.commits[1:], {"message": "Not Found"}, [{"sha": self.COMMIT}],
                        [{"sha": self.COMMIT, "commit": {"committer": {"date": "2021-01-01T00:00:00Z"}}}]):
            with self.subTest(str(commits)[:60]):
                self.refused("publisher text", commits=commits)

    def test_changed_missing_or_reordered_text_is_refused(self):
        text = self.text
        for bad in (text.replace("Er kam", "Er ging"), text.replace("![b](2.jpg)\nEnde.\n", ""),
                    text.replace("# Ein Mann", "# Zwei"), text.replace("![b](2.jpg)\n", ""), ""):
            with self.subTest(bad[-40:]):
                self.refused("publisher text", text=bad)

    def test_original_without_a_rule_or_with_a_translator_is_refused(self):
        with mock.patch.object(oc, "ORIGINALS", {}):
            self.refused("no dated evidence for this original")

    def test_changed_evidence_fails_its_pin_and_forged_evidence_fails_verify(self):
        self.built()
        for name in ("book.html", "event.html", "commits.json", "text.md"):
            raw = (self.src / f"originals/0001/{name}").read_bytes()
            self.put(f"originals/0001/{name}", raw + b" ")
            self.assertIn("differs from its pin", oc.derived_problems(self.out)[0])
            self.put(f"originals/0001/{name}", raw)
        changes = {
            "date": lambda i, e, o: i["rights"]["text"]["humanEvidence"][1].update(date="2010-01-01"),
            "url": lambda i, e, o: i["rights"]["text"]["humanEvidence"][2].update(url="https://evil.example/"),
            "translation": lambda i, e, o: i["pages"][0].update(translations={"en": "Forged."}),
            "dropped": lambda i, e, o: i["rights"]["text"]["humanEvidence"].pop(),
        }
        for name, change in changes.items():
            with self.subTest(name):
                self.built()
                forgeries.forge(self.out, change)
                self.assertTrue(any("pinned sources" in p for p in oc.derived_problems(self.out)))


class Bytes(unittest.TestCase):
    def test_real_headers_pass_and_fakes_fail(self):
        ms = catalog_media.mp3_duration_ms(MP3)
        self.assertEqual(ms, 313)
        self.assertEqual(catalog_media.problems("audio", "audio/mpeg", MP3, ms), [])
        self.assertTrue(catalog_media.problems("audio", "audio/mpeg", MP3, ms + 1000))
        self.assertEqual(catalog_media.problems("image", "image/jpeg", jpeg(8)), [])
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

    def test_unknown_fields_and_sources_are_ignored(self):
        new = {**self.entry, "source": "new-source", "extra": {"a": 1}, "credits": {**self.entry["credits"], "x": 1}}
        self.assertEqual(self.read(items=[new], future=True), ([self.entry["id"]], []))

    def test_unknown_feature_mode_status_kind_and_bad_items_are_skipped_alone(self):
        for change in ({"requires": ["holograms"]}, {"modes": ["smell"]}, {"humanStatus": "certified"}, {"kind": "game"},
                       {"bytes": -1}, {"file": "items/de/../../x.0123456789ab.json"}, {"sha256": 5}):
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
        data = {"image": jpeg(block + 8), "audio": MP3 + MP3_FRAME * block, "video": b"video"}[kind]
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
            p["translations"] = {"en": "Human English."}
        i["spokenLanguage"] = "de"
        i["credits"].update(narrators=["Jula Eberth"], illustrators=["I. Maler"])
        i["rights"].update(audio=self.reviewed, image=self.reviewed, translations={"en": self.right})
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

import contextlib
import copy
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import input_bundle as ib
import input_clean as ic
import input_provenance as prov
import input_purge as ip
import upload_input_bands as up

VIDEO = sorted(prov.BLOCKED_VIDEOS)[0]
ROOT = HERE.parents[1]


def sentence(lang, n, **extra):
    return {"id": f"tatoeba:{lang}:{n}", "kind": "sentence", "lang": lang, "text": f"w{n}", "license": prov.TATOEBA_LICENSE,
            "lemmas": [f"w{n}"], "tokens": [{"surface": f"w{n}", "lemma": f"w{n}"}],
            "source": {"name": "tatoeba", "sentenceIds": {lang: str(n), "en": str(n)}}, **extra}


def bundle(lang, episode=False):
    out = {"format": "polingual-input", "version": 1, "lang": lang, "attribution": ["t"], "coverage": {}, "tatoebaItems": 1,
           "tatoebaIdsMatched": 1, "items": [sentence(lang, 1)],
           "units": [{"id": f"set:{lang}:1", "kind": "sentence_set", "itemIds": [f"tatoeba:{lang}:1"]}]}
    if episode:
        out["items"].append({"id": f"video:{VIDEO}:{lang}:0", "kind": "video_segment", "text": "x", "lemmas": ["x"], "license": "CC BY",
                             "tokens": [{"surface": "x", "lemma": "x"}], "media": {"videoId": VIDEO}, "source": {"name": "youtube"}})
        out["units"].append({"id": f"episode:{VIDEO}:0", "kind": "episode", "itemIds": [f"video:{VIDEO}:{lang}:0"]})
    return out


class Store:
    def __init__(self, base, files):
        self.base, self.files = base, dict(files)
        self.calls, self.fail_on, self.before_call = [], None, None

    def get(self, name, fresh=True):
        return self.files.get(name)

    def md5(self, name):
        return hashlib.md5(self.files.get(name, b"")).hexdigest()

    def act(self, op, name):
        if self.before_call:
            self.before_call(op, name)
        if self.fail_on == (op, name):
            raise ip.Refused(f"{op} {name} failed")
        self.calls.append((op, name))

    def put(self, name, body, replace=False):
        self.act("put", name)
        if name in self.files and not replace:
            raise ip.Refused("overwrite")
        self.files[name] = body

    def delete(self, name):
        self.act("delete", name)
        del self.files[name]


class Provenance(unittest.TestCase):
    def test_each_blocked_video_is_refused(self):
        self.assertEqual(len(prov.BLOCKED_VIDEOS), 3)
        for v in prov.BLOCKED_VIDEOS:
            with self.subTest(v=v):
                b = bundle("es")
                b["units"][0]["credit"] = f"https://youtu.be/{v}"
                with self.assertRaises(prov.ProvenanceError):
                    prov.check(b)

    def test_caption_text_and_translation_are_refused(self):
        self.assertEqual(len(prov.CAPTIONS), 724)
        for text in ("Ein sonniger Tag, ein Mädchen ist in ihrem Zimmer.", "  UN  día soleado, una niña está en su cuarto. "):
            for key in ("text", "translation"):
                b = bundle("es")
                b["items"][0][key] = text
                self.assertTrue(any("blocked caption" in p for p in prov.problems(b)), (key, text))

    def test_unknown_origin_fails_closed(self):
        cases = [{"source": {}}, {"source": {"name": "youtube"}}, {"license": None}, {"translationSource": "machine"},
                 {"translationSource": "unknown"}, {"media": {"videoId": "abc"}}, {"kind": "video_segment"}, {"text": ""},
                 {"source": {"name": "tatoeba", "sentenceIds": {"en": "1"}}},
                 {"source": {"name": "tatoeba", "sentenceIds": {"es": "1"}}, "translation": "x"}]
        self.assertEqual(prov.problems(bundle("es")), [])
        for change in cases:
            with self.subTest(change=change):
                b = bundle("es")
                b["items"][0].update(change)
                self.assertTrue(prov.problems(b))

    def test_episode_units_and_missing_items_fail(self):
        for change in ({"kind": "episode"}, {"id": "episode:x:0"}, {"itemIds": ["gone"]}, {"itemIds": []}):
            b = bundle("es")
            b["units"][0].update(change)
            self.assertTrue(prov.problems(b), change)

    def test_reviewed_exception_is_bound_to_its_text(self):
        b = bundle("ar")
        item = sentence("ar", 672254, text="هو يجري", source={"name": "tatoeba", "sentenceIds": {"en": "672254"}})
        b.update(items=[item], units=[])
        self.assertEqual(prov.problems(b), [])
        item["text"] = "هي تجري"
        self.assertTrue(prov.problems(b))

    def test_open_sources_need_an_open_licence(self):
        b = bundle("es")
        b["items"][0].update(source={"name": "storyweaver"}, license="CC BY 4.0")
        self.assertEqual(prov.problems(b, prov.OPEN), [])
        self.assertTrue(prov.problems(b))
        for bad in ("CC BY-NC 4.0", "CC BY 4.0 NC", "unknown", None):
            b["items"][0]["license"] = bad
            self.assertTrue(prov.problems(b, prov.OPEN), bad)

    def test_builder_and_uploader_refuse_episodes(self):
        self.assertFalse(hasattr(ib, "video_items") or hasattr(ib, "episode_units"))
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(prov.ProvenanceError):
                ib.write_bundle(bundle("es", True), Path(d))
            self.assertEqual(list(Path(d).iterdir()), [])
        with self.assertRaises(prov.ProvenanceError):
            up.gated_body("es.b500.p0.x.json", json.dumps(bundle("es", True)).encode())

    def test_committed_input_files_pass(self):
        paths = [ROOT / "scripts/fixtures/polingual-input/es.json", *sorted((ROOT / "polingual/public/input/sample").glob("*.json"))]
        self.assertEqual(len(paths), 30)
        for path in paths:
            with self.subTest(path=path.name):
                prov.check(json.loads(path.read_text()))


class Http(unittest.TestCase):
    def reader(self, code, body=b"{}"):
        return ip.PublicReader("https://x.test", lambda *a: (code, body, {}))

    def test_only_not_found_counts_as_missing(self):
        self.assertIsNone(self.reader(404).get("a"))
        self.assertIsNone(self.reader(400, b'{"code":"NoSuchKey"}').get("a"))
        for code, body in ((400, b"{}"), (400, b"x"), (401, b""), (403, b""), (429, b""), (500, b"")):
            with self.assertRaises(ip.Refused):
                self.reader(code, body).get("a")

    def test_writer_never_overwrites_objects_and_pins_the_project(self):
        sent = []
        w = ip.Writer("k", lambda *a: sent.append(a) or (200, b"", {}))
        w.put("a.json", b"x")
        w.put("manifest.json", b"x", replace=True)
        self.assertEqual([c[3]["x-upsert"] for c in sent], ["false", "true"])
        with mock.patch.dict("os.environ", {"SUPABASE_URL": "https://other.supabase.co", "SUPABASE_SERVICE_ROLE_KEY": "k"}):
            with self.assertRaises(ip.Refused):
                ip.writer_from_env()


class Stages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.evidence, self.out, self.bands = root / "evidence", root / "work", root / "bands"
        self.evidence.mkdir()
        self.bands.mkdir()
        langs = {}
        old = {}
        live = {}
        for lang in (*ic.OLD, "nl"):
            b = bundle(lang, lang in ic.OLD)
            name, body = ic.named(b)
            if lang in ic.OLD:
                old[lang] = name
            (self.evidence / name).write_bytes(body)
            live[name] = body
            langs[lang] = {"file": name, "items": len(b["items"]), "units": len(b["units"]), "coverage": {}}
        band = {"format": "polingual-input-band", "lang": "nl", "band": 500, "units": [],
                "items": [{k: v for k, v in sentence("nl", 5).items() if k != "tokens"} | {"tok": [[0, 2]]}]}
        raw = json.dumps(band).encode()
        self.band = f"nl.b500.p0.{hashlib.sha256(raw).hexdigest()[:12]}.json"
        (self.bands / self.band).write_bytes(raw)
        live[self.band] = raw
        langs["nl"]["graded"] = {"files": {"500": [{"file": self.band}]}}
        manifest = {"format": "polingual-input", "bandBase": None, "bandBaseEnv": "X", "credits": [], "langTags": "BCP-47",
                    "lemmaEvaluation": {}, "inputs": {}, "langs": langs}
        self.before = ic.dump_manifest(manifest)
        (self.evidence / "manifest.json").write_bytes(self.before)
        (self.evidence / ic.MARKER).write_text("x")
        live["manifest.json"] = self.before
        for target, name, value in ((ic, "OLD", old), (ip, "ALLOWED", frozenset(old.values())), (ip, "LANG_COUNT", 8)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        with contextlib.redirect_stdout(io.StringIO()):
            ic.main(["--evidence", str(self.evidence), "--out", str(self.out)])
        self.old = sorted(old.values())
        self.storage, self.web = Store("storage", live), Store("web", live)
        self.made = 0

    @property
    def work(self):
        return ip.Work(self.out, self.evidence)

    def writer(self):
        self.made += 1
        return self.storage

    def run_stage(self, *argv, confirm=None):
        args = [argv[0], "--work", str(self.out), "--evidence", str(self.evidence), "--bands", str(self.bands), *argv[1:]]
        if confirm is not None:
            args += ["--execute", "--confirm", confirm]
        self.output = io.StringIO()
        with contextlib.redirect_stdout(self.output), contextlib.redirect_stderr(self.output):
            return ip.main(args, self.storage, self.web, self.writer)

    def confirmed(self, *argv):
        self.run_stage(*argv)
        lines = [x for x in self.output.getvalue().splitlines() if x.startswith("DRY RUN")]
        return self.run_stage(*argv, confirm=lines[0].split("--confirm ")[1]) if lines else 1

    def attest(self):
        work = self.work
        value = {s: {"manifestSha256": ip.sha(work.sets[s]["manifest.json"]), "counts": ip.check_set(work, s)} for s in work.sets}
        (self.out / "parsers").mkdir(exist_ok=True)
        for name in ip.PARSERS:
            (self.out / "parsers" / f"{name}.json").write_text(json.dumps(value))

    def upload(self):
        self.attest()
        self.assertEqual(self.confirmed("verify"), 0, self.output.getvalue())
        self.assertEqual(self.confirmed("upload-new"), 0, self.output.getvalue())

    def switch(self):
        self.upload()
        self.assertEqual(self.confirmed("check-public", "--phase", "uploaded", "--target", "clean"), 0, self.output.getvalue())
        self.assertEqual(self.confirmed("switch-manifest", "--target", "clean"), 0, self.output.getvalue())

    def deploy_web(self, name="clean"):
        self.web.files = dict(self.work.sets[name])

    def purge_args(self, names=None):
        return ["purge-old", *(x for n in (names or self.old) for x in ("--name", n))]

    def ready_to_purge(self):
        self.switch()
        self.deploy_web()
        self.assertEqual(self.confirmed("check-public", "--phase", "switched", "--target", "clean"), 0, self.output.getvalue())

    def test_full_run_keeps_stages_apart(self):
        self.upload()
        self.assertEqual(self.storage.files["manifest.json"], self.before)
        self.assertTrue(set(self.old) <= set(self.storage.files))
        self.assertEqual(self.confirmed("check-public", "--phase", "uploaded", "--target", "clean"), 0)
        self.assertEqual(self.confirmed("switch-manifest", "--target", "clean"), 0, self.output.getvalue())
        self.assertTrue(set(self.old) <= set(self.storage.files))
        self.deploy_web()
        self.assertEqual(self.confirmed("check-public", "--phase", "switched", "--target", "clean"), 0, self.output.getvalue())
        self.assertEqual(self.confirmed(*self.purge_args()), 0, self.output.getvalue())
        self.assertFalse(set(self.old) & set(self.storage.files))
        self.assertEqual([n for op, n in self.storage.calls if op == "delete"], self.old)
        self.assertEqual(self.confirmed("check-public", "--phase", "purged", "--target", "clean"), 0, self.output.getvalue())

    def test_dry_runs_and_wrong_confirmations_change_nothing(self):
        self.attest()
        stages = (["verify"], ["upload-new"], ["switch-manifest", "--target", "clean"], self.purge_args(),
                  ["check-public", "--phase", "uploaded", "--target", "clean"])
        for argv in stages:
            self.run_stage(*argv)
            for value in ("", "yes", argv[0]):
                self.assertEqual(self.run_stage(*argv, confirm=value), 1, argv)
        self.assertEqual((self.made, self.storage.calls), (0, []))
        self.assertFalse((self.out / "receipts").exists())

    def test_each_stage_needs_the_one_before(self):
        self.attest()
        for argv in (["upload-new"], ["switch-manifest", "--target", "clean"]):
            self.assertEqual(self.confirmed(*argv), 1, argv)
            self.assertIn("is not complete", self.output.getvalue())
        self.upload()
        self.assertEqual(self.confirmed("switch-manifest", "--target", "clean"), 1)
        self.assertIn("check-public-uploaded", self.output.getvalue())
        self.assertNotIn(("put", "manifest.json"), self.storage.calls)

    def test_verify_needs_matching_parser_results(self):
        self.assertEqual(self.confirmed("verify"), 1)
        self.attest()
        path = self.out / "parsers/swift.json"
        value = json.loads(path.read_text())
        value["clean"]["counts"]["es"] = [0, 0]
        path.write_text(json.dumps(value))
        self.assertEqual(self.confirmed("verify"), 1)

    def test_changed_set_voids_receipts(self):
        self.upload()
        path = self.out / "rollback/manifest.json"
        path.write_bytes(path.read_bytes() + b" ")
        self.attest()
        self.assertEqual(self.confirmed("switch-manifest", "--target", "clean"), 1)
        self.assertEqual(self.storage.files["manifest.json"], self.before)

    def test_bad_band_is_refused_locally_and_hosted(self):
        self.upload()
        good = self.storage.files[self.band]
        self.storage.files[self.band] = b"changed"
        self.assertEqual(self.confirmed("check-public", "--phase", "uploaded", "--target", "clean"), 1)
        self.storage.files[self.band] = good
        (self.bands / self.band).write_bytes(b"{}")
        self.assertEqual(self.run_stage("verify"), 1)

    def test_upload_refuses_a_conflict_and_resumes_after_a_failure(self):
        self.attest()
        self.assertEqual(self.confirmed("verify"), 0)
        names = list(self.work.new_objects())
        self.storage.files[names[1]] = b"other"
        self.assertEqual(self.run_stage("upload-new"), 1)
        del self.storage.files[names[1]]
        self.storage.fail_on = ("put", names[2])
        self.assertEqual(self.confirmed("upload-new"), 1)
        self.assertEqual(self.storage.files["manifest.json"], self.before)
        with self.assertRaises(ip.Refused):
            self.work.receipt("upload-new")
        self.storage.fail_on = None
        self.assertEqual(self.confirmed("upload-new"), 0, self.output.getvalue())
        self.assertEqual(sorted(n for op, n in self.storage.calls if op == "put"), sorted(names))

    def test_switch_refuses_an_unknown_or_moving_manifest(self):
        self.upload()
        self.assertEqual(self.confirmed("check-public", "--phase", "uploaded", "--target", "clean"), 0)
        self.storage.files["manifest.json"] = self.before + b" "
        self.assertEqual(self.confirmed("switch-manifest", "--target", "clean"), 1)
        self.storage.files["manifest.json"] = self.before
        self.storage.fail_on = ("put", "manifest.json")
        self.assertEqual(self.confirmed("switch-manifest", "--target", "clean"), 1)
        with self.assertRaises(ip.Refused):
            self.work.receipt("switch-manifest")

    def test_purge_accepts_only_the_exact_names(self):
        self.ready_to_purge()
        good = json.loads(self.storage.files["manifest.json"])["langs"]["nl"]["file"]
        for names in (self.old[:6], self.old + [good], self.old[:6] + ["../x.json"], self.old + self.old[:1], self.old[:6] + ["manifest.json"]):
            self.assertEqual(self.confirmed(*self.purge_args(names)), 1, names)
        self.assertFalse([c for c in self.storage.calls if c[0] == "delete"])

    def test_purge_refuses_while_either_host_references_an_old_name(self):
        self.ready_to_purge()
        for store in (self.storage, self.web):
            saved = store.files["manifest.json"]
            for bad in (self.before, saved + b" ", None, b"{}"):
                store.files["manifest.json"] = bad
                self.assertEqual(self.confirmed(*self.purge_args()), 1)
            store.files["manifest.json"] = saved
        self.assertFalse([c for c in self.storage.calls if c[0] == "delete"])

    def test_purge_stops_when_the_manifest_changes_midway(self):
        self.ready_to_purge()

        def change(op, name):
            if op == "delete":
                self.web.files["manifest.json"] = self.before
        self.storage.before_call = change
        self.assertEqual(self.confirmed(*self.purge_args()), 1)
        self.assertEqual(len([c for c in self.storage.calls if c[0] == "delete"]), 1)

    def test_partial_purge_is_recorded_and_resumes(self):
        self.ready_to_purge()
        self.storage.fail_on = ("delete", self.old[3])
        self.assertEqual(self.confirmed(*self.purge_args()), 1)
        saved = json.loads((self.out / "receipts/purge-old.json").read_text())
        self.assertEqual((saved["complete"], saved["done"]), (False, self.old[:3]))
        self.assertEqual(self.confirmed("check-public", "--phase", "purged", "--target", "clean"), 1)
        self.storage.fail_on = None
        self.assertEqual(self.confirmed(*self.purge_args()), 0, self.output.getvalue())

    def test_purge_needs_intact_evidence(self):
        self.ready_to_purge()
        (self.evidence / self.old[0]).write_bytes(b"x")
        self.assertEqual(self.confirmed(*self.purge_args()), 1)
        self.assertFalse([c for c in self.storage.calls if c[0] == "delete"])

    def test_public_check_fails_while_the_web_serves_an_old_file(self):
        self.switch()
        self.deploy_web()
        self.web.files[self.old[0]] = b"x"
        self.assertEqual(self.confirmed("check-public", "--phase", "switched", "--target", "clean"), 1)

    def test_rollback_works_when_the_clean_set_bands_and_manifest_are_broken(self):
        self.ready_to_purge()
        self.assertEqual(self.confirmed(*self.purge_args()), 0)
        for name in set(self.work.sets["clean"]) - {"manifest.json"}:
            self.storage.files.pop(name)
        self.storage.files.pop(self.band)
        (self.bands / self.band).unlink()
        for broken in (b"{broken", None):
            self.storage.files["manifest.json"] = broken
            self.assertEqual(self.confirmed("switch-manifest", "--target", "rollback"), 0, self.output.getvalue())
            self.assertEqual(self.storage.files["manifest.json"], self.work.sets["rollback"]["manifest.json"])
        with self.assertRaises(ip.Refused):
            self.work.receipt("check-public-switched")

    def test_rollback_needs_its_own_objects_and_the_old_set_is_no_target(self):
        self.switch()
        work = self.work
        self.assertFalse(ip.referenced(work.manifest("clean")) & ip.referenced(work.manifest("rollback")))
        name = next(n for n in work.sets["rollback"] if n != "manifest.json")
        del self.storage.files[name]
        self.assertEqual(self.confirmed("switch-manifest", "--target", "rollback"), 1)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            ip.parse(["switch-manifest", "--target", "evidence"])

    def test_failed_checks_exit_nonzero_and_print_no_confirmation(self):
        self.storage.files["manifest.json"] = self.before
        for argv in (["check-public", "--phase", "uploaded", "--target", "clean"], self.purge_args()):
            self.assertEqual(self.run_stage(*argv), 1)
            self.assertNotIn("--confirm", self.output.getvalue())

    def test_diff_allows_only_episode_changes(self):
        old = bundle("es", True)
        new = ic.strip(old)
        self.assertEqual(ic.diff_problems(old, new), [])
        for change in (lambda b: b["items"].clear(), lambda b: b["units"].clear(), lambda b: b.update(version=2)):
            bad = copy.deepcopy(new)
            change(bad)
            self.assertTrue(ic.diff_problems(old, bad))


if __name__ == "__main__":
    unittest.main()

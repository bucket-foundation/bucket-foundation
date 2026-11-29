#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import input_clean as ic
import input_provenance as prov

PROJECT = "https://xbwblxwafphvdeldighd.supabase.co"
BUCKET = "polingual-input"
WEB = "https://www.polingual.com/input"
PUBLIC = f"{PROJECT}/storage/v1/object/public/{BUCKET}"
ALLOWED = frozenset(ic.OLD.values())
LANG_COUNT = 29
PARSERS = ("typescript", "swift", "kotlin")
PHASES = ("uploaded", "switched", "purged")
IMMUTABLE = "public, max-age=31536000, immutable"
BASE_NAME = re.compile(r"^[a-z]{2,3}(?:-[A-Za-z]{2,8})?\.[0-9a-f]{12}\.json$")


class Refused(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Refused(message)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)


def missing(code, body):
    if code == 404:
        return True
    if code != 400:
        return False
    try:
        return json.loads(body).get("code") == "NoSuchKey"
    except (ValueError, AttributeError):
        return False


class PublicReader:
    def __init__(self, base, send=http):
        self.base, self.send = base, send

    def get(self, name, fresh=True):
        query = f"?check={time.time_ns()}" if fresh else ""
        code, body, _ = self.send("GET", f"{self.base}/{name}{query}")
        if missing(code, body):
            return None
        require(code == 200, f"GET {name} returned {code}")
        return body

    def md5(self, name):
        code, _, headers = self.send("HEAD", f"{self.base}/{name}")
        require(code == 200, f"HEAD {name} returned {code}")
        return {k.lower(): v for k, v in headers.items()}.get("etag", "").removeprefix("W/").strip('"')


class Writer:
    def __init__(self, key, send=http):
        self.key, self.send = key, send

    def call(self, method, name, body=None, headers=None):
        auth = {"Authorization": f"Bearer {self.key}", "apikey": self.key, **(headers or {})}
        return self.send(method, f"{PROJECT}/storage/v1/object/{BUCKET}/{name}", body, auth)[0]

    def put(self, name, body, replace=False):
        cache = "no-cache" if replace else IMMUTABLE
        code = self.call("POST", name, body, {"Content-Type": "application/json", "cache-control": cache, "x-upsert": str(replace).lower()})
        require(code in (200, 201), f"PUT {name} returned {code}")

    def delete(self, name):
        code = self.call("DELETE", name)
        require(code in (200, 204), f"DELETE {name} returned {code}")


def writer_from_env():
    url = (os.environ.get("SUPABASE_URL") or "").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    require(url == PROJECT and key, f"set SUPABASE_URL={PROJECT} and SUPABASE_SERVICE_ROLE_KEY")
    return Writer(key)


class Work:
    def __init__(self, root, evidence):
        self.root, self.evidence = Path(root), Path(evidence)
        self.sets = {name: self.read(self.root / name) for name in ("clean", "rollback")}
        self.before = (self.evidence / "manifest.json").read_bytes()
        h = hashlib.sha256()
        for name, files in self.sets.items():
            for file, body in sorted(files.items()):
                h.update(f"{name}/{file} {sha(body)}\n".encode())
        self.digest = h.hexdigest()

    @staticmethod
    def read(path):
        require((path / "manifest.json").is_file(), f"{path} has no manifest")
        return {p.name: p.read_bytes() for p in path.iterdir() if p.is_file()}

    def manifest(self, name):
        return json.loads(self.sets[name]["manifest.json"])

    def new_objects(self):
        changed = {self.manifest("clean")["langs"][lang]["file"] for lang in ic.OLD}
        out = {n: self.sets["clean"][n] for n in sorted(changed)}
        out.update({n: b for n, b in sorted(self.sets["rollback"].items()) if n != "manifest.json"})
        return out

    def receipt(self, stage):
        path = self.root / "receipts" / f"{stage}.json"
        data = json.loads(path.read_text()) if path.is_file() else None
        require(data and data.get("digest") == self.digest and data.get("complete") is True, f"stage {stage} is not complete for this set")
        return data

    def record(self, stage, **data):
        path = self.root / "receipts" / f"{stage}.json"
        path.parent.mkdir(exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"stage": stage, "digest": self.digest, "at": int(time.time()), **data}, indent=1) + "\n")
        tmp.replace(path)

    def drop(self, stage):
        (self.root / "receipts" / f"{stage}.json").unlink(missing_ok=True)


def band_names(manifest):
    return sorted(p["file"] for e in manifest["langs"].values() for ps in e.get("graded", {}).get("files", {}).values() for p in ps)


def referenced(manifest):
    names = {e["file"] for e in manifest["langs"].values()} | set(band_names(manifest))
    return names | {e["file"] for e in manifest.get("cognates", {}).values()}


def live_manifest(reader):
    body = reader.get("manifest.json")
    require(body is not None, f"{reader.base} has no manifest")
    data = json.loads(body)
    require(isinstance(data.get("langs"), dict) and data["langs"], f"{reader.base} manifest is unreadable")
    return body, data


def check_set(work, name):
    files, manifest = work.sets[name], work.manifest(name)
    require(len(manifest["langs"]) == LANG_COUNT, f"{name} lists {len(manifest['langs'])} languages")
    require(set(manifest["langs"]) == set(json.loads(work.before)["langs"]), f"{name} languages changed")
    names = {e["file"] for e in manifest["langs"].values()}
    require(names | {"manifest.json"} == set(files), f"{name} files and manifest differ")
    raw = files["manifest.json"].decode()
    require(not any(x in raw for x in ALLOWED | prov.BLOCKED_VIDEOS), f"{name} manifest names a blocked file or video")
    counts = {}
    for lang, entry in manifest["langs"].items():
        body = files[entry["file"]]
        require(BASE_NAME.match(entry["file"]) and sha(body)[:12] == entry["file"].split(".")[-2], f"{entry['file']} hash mismatch")
        bundle = json.loads(body)
        require(bundle["format"] == "polingual-input" and bundle["lang"] == lang, f"{entry['file']} has the wrong header")
        prov.check(bundle)
        require((len(bundle["items"]), len(bundle["units"])) == (entry["items"], entry["units"]), f"{entry['file']} counts differ")
        counts[lang] = [entry["items"], entry["units"]]
    return counts


def check_band(name, body, lang, rank):
    require(sha(body)[:12] == name.split(".")[-2], f"{name} hash mismatch")
    b = json.loads(body)
    require((b.get("format"), b.get("lang"), str(b.get("band"))) == ("polingual-input-band", lang, rank), f"{name} has the wrong header")
    prov.check(b)
    for item in b["items"]:
        size = len(item["text"])
        for tok in item["tok"]:
            require(len(tok) in (2, 3) and all(type(x) is int for x in tok[:2]), f"{name} {item['id']} has a bad token")
            require(tok[0] >= 0 and tok[1] > 0 and tok[0] + tok[1] <= size, f"{name} {item['id']} token is out of range")
            require(len(tok) == 2 or isinstance(tok[2], str), f"{name} {item['id']} has a bad lemma")
    return len(b["items"])


def check_local(work, bands, need_parsers=True):
    counts = {name: check_set(work, name) for name in work.sets}
    old_manifest, old = ic.read_evidence(work.evidence)
    for lang in ic.OLD:
        new = json.loads(work.sets["clean"][work.manifest("clean")["langs"][lang]["file"]])
        require(not ic.diff_problems(old[lang], new), f"{lang} differs outside episode data")
    for lang in set(old_manifest["langs"]) - set(ic.OLD):
        require(work.manifest("clean")["langs"][lang] == old_manifest["langs"][lang], f"{lang} manifest entry changed")
    clean, rollback = referenced(work.manifest("clean")), referenced(work.manifest("rollback"))
    require(not clean & rollback, "clean and rollback sets share objects")
    require(not rollback & referenced(old_manifest), "rollback uses a current object")
    require(band_names(work.manifest("clean")) == band_names(old_manifest), "band list changed")
    total = items = 0
    for lang, entry in work.manifest("clean")["langs"].items():
        for rank, parts in entry.get("graded", {}).get("files", {}).items():
            for p in parts:
                items += check_band(p["file"], (Path(bands) / p["file"]).read_bytes(), lang, rank)
                total += 1
    parsers = {}
    for name in PARSERS:
        path = work.root / "parsers" / f"{name}.json"
        got = json.loads(path.read_text()) if path.is_file() else {}
        parsers[name] = all(got.get(s) == {"manifestSha256": sha(work.sets[s]["manifest.json"]), "counts": counts[s]} for s in work.sets)
    require(not need_parsers or all(parsers.values()), f"parser checks incomplete: {parsers}")
    return {"languages": LANG_COUNT, "bands": total, "bandItems": items, "parsers": parsers, "reviewedExceptions": sorted(prov.REVIEWED)}


def confirm_value(stage, work, detail=""):
    return ":".join(x for x in (stage, detail, work.digest[:12]) if x)


def gate(args, work, detail=""):
    expected = confirm_value(args.stage, work, detail)
    if not args.execute:
        print(f"DRY RUN. To execute: --execute --confirm {expected}")
        return False
    require(args.confirm == expected, "confirmation value does not match")
    return True


def check_objects(reader, objects):
    for name, body in objects.items():
        require(reader.get(name) == body, f"{reader.base}/{name} is missing or different")


def check_dependencies(reader, work, bands, target):
    files = work.sets[target]
    check_objects(reader, {n: b for n, b in files.items() if n != "manifest.json"})
    for name in band_names(work.manifest(target)):
        local = hashlib.md5((Path(bands) / name).read_bytes()).hexdigest()
        require(reader.md5(name) == local, f"hosted band {name} differs from the verified copy")


def verify(args, work, storage, web, writer):
    result = check_local(work, args.bands, need_parsers=args.execute)
    print(json.dumps(result, indent=1))
    if gate(args, work):
        work.record("verify", complete=True, result=result)


def upload_new(args, work, storage, web, writer):
    work_ready = check_local(work, args.bands, need_parsers=args.execute)
    plan = {}
    for name, body in work.new_objects().items():
        live = storage.get(name)
        require(live in (None, body), f"{name} exists with different bytes")
        plan[name] = "present" if live == body else "upload"
    print(json.dumps({"plan": plan, "parsers": work_ready["parsers"]}, indent=1))
    if not gate(args, work):
        return
    work.receipt("verify")
    body, _ = live_manifest(storage)
    require(body == work.before, "live manifest is not the recorded one")
    out, done = writer(), []
    work.record("upload-new", complete=False, done=done)
    for name, action in plan.items():
        if action == "upload":
            out.put(name, work.new_objects()[name])
        require(storage.get(name) == work.new_objects()[name], f"{name} read-back differs")
        done.append(name)
        work.record("upload-new", complete=False, done=done)
    work.record("upload-new", complete=True, done=done)


def switch_manifest(args, work, storage, web, writer):
    target = work.sets[args.target]["manifest.json"]
    rollback = args.target == "rollback"
    live = storage.get("manifest.json")
    require(live is not None or rollback, "live manifest is missing")
    live_sha = sha(live or b"")
    sources = {sha(work.before), *(sha(f["manifest.json"]) for f in work.sets.values())}
    allowed = rollback or live_sha in sources
    print(json.dumps({"target": args.target, "from": live_sha[:12], "to": sha(target)[:12], "allowed": allowed}, indent=1))
    require(allowed, "live manifest is not an allowed source")
    if not gate(args, work, f"{args.target}-from-{live_sha[:12]}"):
        return
    if rollback:
        check_set(work, "rollback")
        check_objects(storage, {n: b for n, b in work.sets["rollback"].items() if n != "manifest.json"})
    else:
        for stage in ("verify", "upload-new", "check-public-uploaded"):
            work.receipt(stage)
        check_local(work, args.bands)
        check_objects(storage, work.new_objects())
        check_dependencies(storage, work, args.bands, "clean")
    require(storage.get("manifest.json") == live, "live manifest changed during checks")
    for stage in ("switch-manifest", "check-public-switched", "check-public-purged"):
        work.drop(stage)
    if live != target:
        writer().put("manifest.json", target, replace=True)
    require(storage.get("manifest.json") == target, "manifest read-back differs; stop and inspect")
    work.record("switch-manifest", complete=True, target=args.target)


def check_public(args, work, storage, web, writer):
    target = work.sets[args.target]["manifest.json"]
    old = sorted(ALLOWED)
    prior = {"uploaded": "upload-new", "switched": "switch-manifest", "purged": "purge-old"}[args.phase]
    failures = []

    def attempt(fn, *a):
        try:
            fn(*a)
        except Refused as e:
            failures.append(str(e))

    def same_manifest(reader):
        require(reader.get("manifest.json") == target and reader.get("manifest.json", fresh=False) == target, f"{reader.base} manifest is not {args.target}")

    def absent(reader, name):
        require(reader.get(name) is None and reader.get(name, fresh=False) is None, f"{reader.base}/{name} is still public")

    if args.phase == "uploaded":
        attempt(check_objects, storage, work.new_objects())
        attempt(check_dependencies, storage, work, args.bands, args.target)
    else:
        for reader in (storage, web):
            attempt(same_manifest, reader)
            attempt(check_objects, reader, {n: b for n, b in work.sets[args.target].items() if n != "manifest.json"})
        for name in old:
            attempt(absent, web, name)
            if args.phase == "purged":
                attempt(absent, storage, name)
    print(json.dumps({"phase": args.phase, "target": args.target, "ok": not failures, "failures": failures}, indent=1))
    require(not failures, f"{len(failures)} public checks failed")
    if not gate(args, work, f"{args.phase}-{args.target}"):
        return
    done = work.receipt(prior)
    require(args.phase != "switched" or done["target"] == args.target, "switch target differs")
    work.record(f"check-public-{args.phase}", complete=True, target=args.target)


def purge_old(args, work, storage, web, writer):
    names = args.name
    require(len(names) == len(set(names)) and set(names) <= ALLOWED, "a name is repeated or outside the allowlist")
    require(set(names) == ALLOWED, "name all seven allowed files")
    safe = {sha(files["manifest.json"]) for files in work.sets.values()}
    problems = []

    def check_hosts():
        for reader in (storage, web):
            body, data = live_manifest(reader)
            hit = sorted(set(names) & referenced(data))
            require(not hit, f"{reader.base} manifest still references {hit}")
            require(sha(body) in safe, f"{reader.base} manifest is not a verified set")

    try:
        check_hosts()
    except Refused as e:
        problems.append(str(e))
    print(json.dumps({"delete": names, "blockedBy": problems}, indent=1))
    require(not problems, "; ".join(problems))
    detail = hashlib.sha256("\n".join(sorted(names)).encode()).hexdigest()[:8]
    if not gate(args, work, detail):
        return
    for stage in ("verify", "upload-new", "switch-manifest", "check-public-switched"):
        work.receipt(stage)
    require(work.receipt("switch-manifest")["target"] == work.receipt("check-public-switched")["target"], "public check is for another target")
    for name in names:
        saved = (work.evidence / name).read_bytes()
        require(sha(saved)[:12] == name.split(".")[-2], f"evidence copy of {name} is damaged")
    out, done = writer(), []
    work.record("purge-old", complete=False, done=done)
    for name in names:
        check_hosts()
        live = storage.get(name)
        if live is not None:
            require(live == (work.evidence / name).read_bytes(), f"{name} differs from the evidence copy")
            out.delete(name)
        require(storage.get(name) is None, f"{name} is still readable after delete")
        done.append(name)
        work.record("purge-old", complete=False, done=done)
    work.record("purge-old", complete=True, done=done)


STAGES = {"verify": verify, "upload-new": upload_new, "switch-manifest": switch_manifest,
          "purge-old": purge_old, "check-public": check_public}


def parse(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="stage", required=True)
    cache = Path.home() / ".cache"
    for stage in STAGES:
        p = sub.add_parser(stage)
        p.add_argument("--work", default=str(cache / "polingual-input-1a"))
        p.add_argument("--evidence", default=str(cache / "polingual-input-evidence-NEVER-RESTORE"))
        p.add_argument("--bands", default=str(cache / "polingual-input-bands"))
        p.add_argument("--execute", action="store_true")
        p.add_argument("--confirm", default="")
        if stage in ("switch-manifest", "check-public"):
            p.add_argument("--target", choices=("clean", "rollback"), required=True)
        if stage == "check-public":
            p.add_argument("--phase", choices=PHASES, required=True)
        if stage == "purge-old":
            p.add_argument("--name", action="append", required=True)
    return ap.parse_args(argv)


def main(argv=None, storage=None, web=None, writer=writer_from_env):
    args = parse(argv)
    try:
        work = Work(args.work, args.evidence)
        STAGES[args.stage](args, work, storage or PublicReader(PUBLIC), web or PublicReader(WEB), writer)
    except (Refused, prov.ProvenanceError, OSError, ValueError) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

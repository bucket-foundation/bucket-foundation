import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { chmodSync, cpSync, existsSync, mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SCRIPT = join(HERE, "polingual-deploy.sh");
const APP_SCRIPTS = join(HERE, "..", "polingual", "scripts");
const OLD = "es.32b6f1d49094.json";
const VIDEO = "GVwdwoC5Lvk";

function writeInput(dir) {
  mkdirSync(dir, { recursive: true });
  const langs = {};
  for (let i = 0; i < 29; i++) {
    const lang = `a${String.fromCharCode(97 + Math.floor(i / 26))}${String.fromCharCode(97 + (i % 26))}`;
    const id = `tatoeba:${lang}:${i}`;
    const item = { id, kind: "sentence", text: `w${i}`, license: "CC-BY 2.0 FR", source: { name: "tatoeba", sentenceIds: { [lang]: String(i), en: "1" } } };
    const body = JSON.stringify({ lang, items: [item], units: [{ id: "set:1", kind: "sentence_set", itemIds: [id] }] });
    const file = `${lang}.${createHash("sha256").update(body).digest("hex").slice(0, 12)}.json`;
    writeFileSync(join(dir, file), body);
    langs[lang] = { file };
  }
  writeFileSync(join(dir, "manifest.json"), JSON.stringify({ langs }));
  return Object.values(langs).map((l) => l.file);
}

function checkout({ name, config = true }) {
  const root = mkdtempSync(join(tmpdir(), "pol-deploy-"));
  if (name) {
    mkdirSync(join(root, "polingual"));
    mkdirSync(join(root, "node_modules"));
    writeFileSync(join(root, "polingual", "package.json"), `{\n  "name": "${name}"\n}\n`);
    if (config) writeFileSync(join(root, "polingual", "next.config.mjs"), "export default {};\n");
    mkdirSync(join(root, "polingual", "scripts"));
    for (const f of ["input_static_check.py", "input_provenance.py", "input_provenance.json"]) cpSync(join(APP_SCRIPTS, f), join(root, "polingual", "scripts", f));
    writeInput(join(root, "polingual", "public", "input"));
  }
  return root;
}

function run(root, extra = [], env = {}) {
  const state = mkdtempSync(join(tmpdir(), "pol-state-"));
  const r = spawnSync("bash", [SCRIPT, "--checkout", root, "--check-only", ...extra], {
    encoding: "utf8",
    env: { ...process.env, POLINGUAL_DEPLOY_SKIP_GIT: "1", POLINGUAL_DEPLOY_STATE: state, ...env },
  });
  return { code: r.status, err: r.stderr, out: r.stdout, state };
}

test("a checkout with no polingual app is refused", () => {
  const r = run(checkout({ name: null }));
  assert.equal(r.code, 1);
  assert.match(r.err, /no polingual\/package\.json/);
});

test("a folder that holds another app is refused", () => {
  const r = run(checkout({ name: "bucket-foundation" }));
  assert.equal(r.code, 1);
  assert.match(r.err, /is not the polingual app/);
});

test("the polingual app passes the checks", () => {
  const r = run(checkout({ name: "polingual" }));
  assert.equal(r.code, 0, r.err);
  assert.match(r.out, /checks pass/);
});

test("a second deploy inside a day is refused unless it is a hotfix", () => {
  const root = checkout({ name: "polingual" });
  const state = mkdtempSync(join(tmpdir(), "pol-state-"));
  writeFileSync(join(state, "last"), String(Math.floor(Date.now() / 1000) - 3600));
  const env = { ...process.env, POLINGUAL_DEPLOY_SKIP_GIT: "1", POLINGUAL_DEPLOY_STATE: state };
  const refused = spawnSync("bash", [SCRIPT, "--checkout", root, "--check-only"], { encoding: "utf8", env });
  assert.equal(refused.status, 1);
  assert.match(refused.stderr, /one a day/);
  const hotfix = spawnSync("bash", [SCRIPT, "--checkout", root, "--check-only", "--hotfix"], { encoding: "utf8", env });
  assert.equal(hotfix.status, 0, hotfix.stderr);
});

const NEW = "dpl_new";
const OLD_ID = "dpl_old";
const HOST = "polingual-new1-team.vercel.app";
const OLD_HOST = "polingual-old1-team.vercel.app";

const VERCEL = String.raw`#!/usr/bin/env python3
import json, os, shutil, signal, subprocess, sys, time
E, C, A = os.environ.get, os.environ["CALLS"], sys.argv[1:]
case = E("CASE", "ok")
S = C + ".state"
st = json.load(open(S)) if os.path.exists(S) else {"live": "dpl_old", "made": 0}
save = lambda: json.dump(st, open(S, "w"))
open(C, "a").write(" ".join(A) + "\n")
def out(v): print(json.dumps(v)); sys.exit(0)
def row(i):
    new = i == "dpl_new"
    at = st["made"] if new else (2000 if i == "dpl_old" else 1000)
    return {"id": i, "name": "polingual", "url": "${HOST}" if new else "polingual-old1-team.vercel.app", "target": "production", "readyState": "READY", "createdAt": at}
if A[0] == "--version":
    print("Vercel CLI"); print("49.0.0" if case == "cli-version" else "50.26.1")
elif A[:2] == ["deploy", "--help"]:
    print("" if case == "no-skip-domain" else "--skip-domain")
elif A[0] == "pull":
    os.makedirs(".vercel", exist_ok=True); open(".vercel/project.json", "w").write('{"projectName": "polingual"}')
elif A[0] == "build":
    shutil.copytree("public", ".vercel/output/static"); open(".vercel/output/config.json", "w").write("play/tv")
    if E("BUILD_HOOK"): subprocess.run(["bash", "-c", E("BUILD_HOOK")], check=True)
elif A[0] == "list":
    if case == "list-error": sys.exit(1)
    if case == "list-no-paging": out({"deployments": []})
    if case == "list-stuck": out({"deployments": [], "pagination": {"next": 5}})
    if "--next" in A: out({"deployments": [row("dpl_older")], "pagination": {"next": None}})
    rows = [row("dpl_old")]
    if st["made"] and case != "missing-after": rows.insert(0, row("dpl_new"))
    if st["made"] and case == "two-new": rows.insert(0, row("dpl_other"))
    out({"deployments": rows, "pagination": {"next": 1500}})
elif A[0] == "deploy":
    st["made"] = int(time.time() * 1000) + 1
    if case == "old-created": st["made"] = 3000
    if case == "upload-moves-domain": st["live"] = "dpl_new"
    save()
    if case == "kill": os.kill(os.getppid(), signal.SIGKILL); sys.exit(1)
    if case == "deploy-error": sys.exit(1)
    urls = ["https://${HOST}", "https://polingual-old1-team.vercel.app"]
    if case == "old-url-first": urls.reverse()
    print("\n".join(urls), file=sys.stderr)
    if case == "text-before-json": print(urls[1])
    v = {"id": "dpl_new", "url": urls[0] if case != "old-url-first" else urls[1], "target": "production", "readyState": "READY"}
    if case == "returns-old": v.update(id="dpl_old", url="https://polingual-old1-team.vercel.app")
    if case == "returns-older": v.update(id="dpl_older", url="https://polingual-old1-team.vercel.app")
    if case == "url-mismatch": v["url"] = "https://polingual-old1-team.vercel.app"
    if case == "other-host": v["url"] = "https://evil.example.com"
    if case == "no-id": del v["id"]
    if case == "preview": v["target"] = None
    if case == "two-json": print(json.dumps(v))
    out(v)
elif A[0] == "inspect":
    if A[1] == "www.polingual.com":
        if case == "domain-unknown" : out({})
        out(row(st["live"]))
    if case == "inspect-error": sys.exit(1)
    v = row(A[1])
    if case == "other-project": v["name"] = "bucket"
    if case == "no-created": del v["createdAt"]
    if case == "not-ready": v["readyState"] = "ERROR"
    out(v)
elif A[0] == "promote":
    if case == "promote-error": sys.exit(1)
    if case == "promote-error-moved": st["live"] = "dpl_new"; save(); sys.exit(1)
    if case == "promote-kill": os.kill(os.getppid(), signal.SIGKILL); sys.exit(1)
    if case != "promote-queued":
        st["live"] = "dpl_older" if case == "promote-elsewhere" else A[1]
        save()
`.replaceAll("${HOST}", HOST);

const CURL = String.raw`#!/usr/bin/env python3
import json, os, sys
C, A = os.environ["CALLS"], sys.argv[1:]
url, out = A[-1], A[A.index("-o") + 1]
open(C, "a").write("curl " + url + "\n")
where, kind = (os.environ.get("HTTP", "x:ok")).split(":")
host, path = url.removeprefix("https://").split("/", 1)
here = where == ("candidate" if host == "${HOST}" else "live")
bare = path.split("?")[0]
code, body = "200", b""
if bare == "play": body = b"<title>Polingual</title>"
elif bare.startswith("input/") and os.path.isfile("public/" + bare): body = open("public/" + bare, "rb").read()
else: code = "404"
if here:
    if kind == "down": sys.exit(22)
    if kind in ("401", "302"): code = kind
    if kind == "title" and bare == "play": body = b"<title>Other</title>"
    if kind == "manifest" and path == "input/manifest.json": body = b"old"
    if kind == "fresh" and "?deploy=" in path: body = b"old"
    if kind == "base" and bare.startswith("input/a"): body += b" "
    if kind == "oldbase" and bare == "input/es.32b6f1d49094.json": code = "200"
    if kind == "video" and bare == "videos/-TcPOLkccaI.jpg": code = "200"
open(out, "wb").write(body)
print(code, end="")
`.replaceAll("${HOST}", HOST);

function stubs() {
  const bin = mkdtempSync(join(tmpdir(), "pol-bin-"));
  for (const [name, body] of Object.entries({ vercel: VERCEL, curl: CURL, free: '#!/usr/bin/env bash\necho "Mem: 60 1 1 1 1 40"\n' })) {
    writeFileSync(join(bin, name), body);
    chmodSync(join(bin, name), 0o755);
  }
  return bin;
}

function deploy(root, state, env = {}, extra = []) {
  const calls = join(mkdtempSync(join(tmpdir(), "pol-calls-")), "calls");
  writeFileSync(calls, "");
  const r = spawnSync("bash", [SCRIPT, "--checkout", root, ...extra], {
    encoding: "utf8",
    env: { ...process.env, PATH: `${stubs()}:${process.env.PATH}`, CALLS: calls, POLINGUAL_DEPLOY_SKIP_GIT: "1", POLINGUAL_DEPLOY_STATE: state, POLINGUAL_DEPLOY_TRIES: "2", POLINGUAL_DEPLOY_WAIT: "0", ...env },
  });
  return { code: r.status, err: r.stderr, out: r.stdout, calls: readFileSync(calls, "utf8").split("\n") };
}

const fresh = () => [checkout({ name: "polingual" }), mkdtempSync(join(tmpdir(), "pol-state-"))];
const promotions = (r) => r.calls.filter((c) => c.startsWith("promote"));
const uploads = (r) => r.calls.filter((c) => c.startsWith("deploy --prebuilt"));
const failedId = (state) => readFileSync(join(state, "failed-attempt"), "utf8").match(/^id=(.*)$/m)[1];

function safe(r, promoted) {
  assert.ok(!r.calls.some((c) => /^(rollback|alias|redeploy|domains|rolling-release)\b/.test(c)));
  assert.deepEqual(promotions(r), promoted ? [`promote ${NEW} --timeout 3m`] : []);
  for (const u of uploads(r)) assert.equal(u, "deploy --prebuilt --prod --skip-domain --archive=tgz --format=json");
}

function locked(root, state) {
  assert.ok(!existsSync(join(state, "last")));
  const id = failedId(state);
  for (const extra of [[], ["--hotfix"], ["--ack-failed", "wrong"]]) {
    const again = deploy(root, state, {}, extra);
    assert.equal(again.code, 1);
    assert.match(again.err, /did not finish/);
    assert.deepEqual(again.calls, [""]);
  }
  const retry = deploy(root, state, {}, ["--ack-failed", id]);
  assert.equal(retry.code, 0, retry.err);
  assert.match(retry.err, /another production deploy/);
  assert.ok(!existsSync(join(state, "failed-attempt")));
}

for (const name of ["ok", "new-url-first"]) {
  test(`${name}: stages, checks the new deployment, promotes its id, then checks the site`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { CASE: name });
    assert.equal(r.code, 0, r.err);
    safe(r, true);
    const at = r.calls.findIndex((c) => c.startsWith("promote"));
    const candidate = r.calls.map((c, i) => (c.startsWith(`curl https://${HOST}/`) ? i : -1)).filter((i) => i >= 0);
    const live = r.calls.map((c, i) => (c.startsWith("curl https://www.polingual.com/") ? i : -1)).filter((i) => i >= 0);
    assert.equal(candidate.length, 48);
    assert.equal(live.length, 48);
    assert.ok(Math.max(...candidate) < at && Math.min(...live) > at);
    assert.ok(r.calls.filter((c) => c.includes("--next 1500")).length >= 2);
    assert.ok(existsSync(join(state, "last")) && !existsSync(join(state, "failed-attempt")));
    assert.match(deploy(root, state).err, /one a day/);
  });
}

test("an old URL before the new one in the deploy output never reaches promote", () => {
  const [root, state] = fresh();
  const r = deploy(root, state, { CASE: "old-url-first" });
  assert.equal(r.code, 0, r.err);
  safe(r, true);
});

for (const name of ["cli-version", "no-skip-domain", "list-error", "list-no-paging", "list-stuck", "domain-unknown"]) {
  test(`${name}: stops before the upload and leaves no failed attempt`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { CASE: name });
    assert.equal(r.code, 1);
    safe(r, false);
    assert.equal(uploads(r).length, 0);
    assert.ok(!existsSync(join(state, "failed-attempt")) && !existsSync(join(state, "last")));
  });
}

for (const name of ["deploy-error", "kill", "text-before-json", "two-json", "no-id", "returns-old", "returns-older", "url-mismatch", "other-host", "preview",
  "inspect-error", "other-project", "no-created", "old-created", "not-ready", "missing-after", "two-new", "upload-moves-domain"]) {
  test(`${name}: stops after the upload, promotes nothing and locks the retry`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { CASE: name });
    assert.notEqual(r.code, 0);
    assert.equal(uploads(r).length, 1);
    safe(r, false);
    locked(root, state);
  });
}

for (const kind of ["down", "401", "302", "title", "manifest", "fresh", "base", "oldbase", "video"]) {
  test(`${kind} on the new deployment stops before promotion`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { HTTP: `candidate:${kind}` });
    assert.equal(r.code, 1);
    safe(r, false);
    if (kind === "401" || kind === "302") assert.match(r.err, /not bypassed/);
    locked(root, state);
  });
  test(`${kind} on the public site after promotion stops with no rollback`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { HTTP: `live:${kind}` });
    assert.equal(r.code, 1);
    safe(r, true);
    locked(root, state);
  });
}

for (const name of ["promote-error", "promote-error-moved", "promote-kill", "promote-queued", "promote-elsewhere"]) {
  test(`${name}: one promote call, then a stop and a locked retry`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { CASE: name });
    assert.notEqual(r.code, 0);
    safe(r, true);
    locked(root, state);
  });
}

test("a promote that hangs is stopped once and reported", () => {
  const r = spawnSync("python3", ["-B", "-c", `
import sys, subprocess, pathlib, tempfile
sys.path.insert(0, ${JSON.stringify(HERE)})
import polingual_release as p
calls = []
def fake(args, **kw):
    calls.append(args)
    raise subprocess.TimeoutExpired(args, kw["timeout"])
p.subprocess.run = fake
p.live_id = lambda site: "dpl_old"
a = p.Attempt(pathlib.Path(tempfile.mkdtemp()), "c")
try:
    p.promote("dpl_new", "https://www.polingual.com", a, 3, 0)
except p.Stop as e:
    print(len(calls), e)
`], { encoding: "utf8" });
  assert.match(r.stdout, /^1 vercel promote timed out; the domain uses dpl_old/, r.stderr);
});

test("promote is the only command here that can move the domain", () => {
  const source = readFileSync(SCRIPT, "utf8") + readFileSync(join(HERE, "polingual_release.py"), "utf8");
  assert.equal(source.match(/\["vercel", "promote"/g).length, 1);
  assert.equal(source.match(/vercel_json\("deploy"/g).length, 1);
  assert.doesNotMatch(source, /"(alias|rollback|redeploy|rolling-release)"|vercel (alias|rollback|promote |deploy |redeploy)[^f{]*\$|protection-bypass|"--yes"/);
});

test("an acknowledged retry that fails again gets a new id", () => {
  const [root, state] = fresh();
  deploy(root, state, { CASE: "promote-error" });
  const first = failedId(state);
  deploy(root, state, { CASE: "promote-error" }, ["--ack-failed", first]);
  assert.notEqual(failedId(state), first);
  assert.equal(deploy(root, state, {}, ["--ack-failed", first]).code, 1);
});

const inBuild = ".vercel/output/static/input";
const base = `$(ls ${inBuild} | grep -v manifest | head -1)`;
for (const [name, hook] of Object.entries({
  "missing manifest": `rm ${inBuild}/manifest.json`,
  "changed manifest": `echo " " >> ${inBuild}/manifest.json`,
  "missing base": `rm ${inBuild}/${base}`,
  "extra base": `echo '{}' > ${inBuild}/xx.000000000000.json`,
  "damaged base": `echo " " >> ${inBuild}/${base}`,
  "old file name": `echo '{}' > ${inBuild}/${OLD}`,
  "old name in another file": `echo ${OLD} > .vercel/output/note.txt`,
  "blocked video id": `mkdir -p .vercel/output/functions; echo ${VIDEO} > .vercel/output/functions/page.html`,
  "blocked video file name": `mkdir -p .vercel/output/static/videos; : > .vercel/output/static/videos/-TcPOLkccaI.jpg`,
  "caption text": `mkdir -p .vercel/output/static/videos; echo '[{"text":{"es":"Mira el reloj. Tiene un poco de hambre."}}]' > .vercel/output/static/videos/x.json`,
})) {
  test(`build output with ${name} is never uploaded`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { BUILD_HOOK: hook });
    assert.equal(r.code, 1);
    assert.match(r.err, /build output failed/);
    assert.equal(uploads(r).length, 0);
    assert.ok(!existsSync(join(state, "failed-attempt")) && !existsSync(join(state, "last")));
  });
}

test("a checkout without its bases, check or root packages stops before the build", () => {
  for (const breakIt of [(r) => rmSync(join(r, "polingual/public/input"), { recursive: true }), (r) => rmSync(join(r, "polingual/scripts/input_static_check.py")), (r) => rmSync(join(r, "node_modules"), { recursive: true })]) {
    const [root, state] = fresh();
    breakIt(root);
    const r = deploy(root, state);
    assert.equal(r.code, 1);
    assert.deepEqual(r.calls, [""]);
  }
});

import test from "node:test";
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { chmodSync, cpSync, existsSync, linkSync, mkdtempSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, symlinkSync, writeFileSync } from "node:fs";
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
const KEY = "FAKEfake0123456789FAKEfake012345";
const HEADER = `x-vercel-protection-bypass: ${KEY}\n`;
const STATUS = "promote status polingual --timeout 30s";
const HOST = "polingual-new1-team.vercel.app";
const OLD_HOST = "polingual-old1-team.vercel.app";

const VERCEL = String.raw`#!/usr/bin/env python3
import json, os, shutil, signal, subprocess, sys, time
E, C, A = os.environ.get, os.environ["CALLS"], sys.argv[1:]
case = E("CASE", "ok")
S = C + ".state"
FIRST, N = E("LIVE", "dpl_old"), E("NEW_ID", "dpl_new")
st = json.load(open(S)) if os.path.exists(S) else {"live": FIRST, "made": 0}
save = lambda: json.dump(st, open(S, "w"))
open(C, "a").write(" ".join(A) + "\n")
open(C + ".seen", "a").write(json.dumps({"cmd": "vercel", "args": A, "env": dict(os.environ)}) + "\n")
def out(v): print(json.dumps(v)); sys.exit(0)
def row(i):
    new = i == N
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
    rows = [row("dpl_old")] + ([row(FIRST)] if FIRST != "dpl_old" else [])
    if st["made"] and case != "missing-after": rows.insert(0, row(N))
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
    v = {"id": N, "url": urls[0] if case != "old-url-first" else urls[1], "target": "production", "readyState": "READY"}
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
        if case == "live-late" and any(c.startswith("build") for c in open(C)): out(row("dpl_older"))
        if case == "live-error": sys.exit(1)
        if case == "domain-unknown" : out({})
        out(row(st["live"]))
    if case == "inspect-error": sys.exit(1)
    v = row(A[1])
    if case == "other-project": v["name"] = "bucket"
    if case == "no-created": del v["createdAt"]
    if case == "not-ready": v["readyState"] = "ERROR"
    out(v)
elif A[:2] == ["promote", "status"]:
    mode = E("STATUS", "none")
    if mode == "error": sys.exit(1)
    if mode == "error-none": print("> No deployment promotion in progress", file=sys.stderr); sys.exit(1)
    if mode == "late": mode = "pending" if any(c.startswith("build") for c in open(C)) else "none"
    said = {"none": "> No deployment promotion in progress", "pending": "The promotion exceeded its deadline", "rolling": "Rolling Release serving traffic at initial percentage 5",
            "recent": "Success! polingual was promoted", "empty": "", "near": "> No deployment promotion in progress yet"}[mode]
    print("> Checking promotion status of polingual\n" + said, file=sys.stderr)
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
url, sent = A[-1], sys.stdin.read()
open(C + ".seen", "a").write(json.dumps({"cmd": "curl", "args": A, "env": dict(os.environ), "sent": sent, "url": url}) + "\n")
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
    if kind in ("401", "302", "301", "307", "308", "403"): code = kind
    if kind == "title" and bare == "play": body = b"<title>Other</title>"
    if kind == "manifest" and path == "input/manifest.json": body = b"old"
    if kind == "fresh" and "?deploy=" in path: body = b"old"
    if kind == "base" and bare.startswith("input/a"): body += b" "
    if kind == "oldbase" and bare == "input/es.32b6f1d49094.json": code = "200"
    if kind == "video" and bare == "videos/-TcPOLkccaI.jpg": code = "200"
if os.environ.get("REFLECT"): print(sent, file=sys.stderr, end="")
sys.stdout.buffer.write(body)
print(code, end="", file=sys.stderr)
`.replaceAll("${HOST}", HOST);

function stubs() {
  const bin = mkdtempSync(join(tmpdir(), "pol-bin-"));
  for (const [name, body] of Object.entries({ vercel: VERCEL, curl: CURL, free: '#!/usr/bin/env bash\necho "Mem: 60 1 1 1 1 40"\n' })) {
    writeFileSync(join(bin, name), body);
    chmodSync(join(bin, name), 0o755);
  }
  return bin;
}

function files(dir) {
  return readdirSync(dir, { recursive: true }).map((f) => join(dir, f)).filter((f) => statSync(f).isFile());
}

function keyStaysPut(r, log, state) {
  assert.ok(!`${r.stdout}${r.stderr}`.includes(KEY), "key in output");
  for (const f of files(state)) assert.ok(!readFileSync(f, "utf8").includes(KEY), `key in ${f}`);
  for (const c of log) {
    assert.ok(!JSON.stringify([c.args, c.env]).includes(KEY), `key in ${c.cmd} arguments or environment`);
    if (c.cmd !== "curl") continue;
    const url = new URL(c.url);
    assert.equal(c.args[0], "-q");
    assert.equal(c.args[c.args.indexOf("--max-redirs") + 1], "0");
    assert.equal(c.args[c.args.indexOf("--proto") + 1], "=https");
    assert.ok(!c.args.some((a) => /^(-L|--location.*|-b|--cookie|-c|--cookie-jar|-v|--verbose|--trace.*)$/.test(a)));
    assert.equal(c.sent, url.protocol === "https:" && url.host === HOST ? HEADER : "", `wrong header for ${c.url}`);
    if (c.sent) assert.equal(c.args[c.args.indexOf("-H") + 1], "@-");
    else assert.ok(!c.args.includes("-H"));
  }
}

function keyFile(text = `${KEY}\n`, mode = 0o600) {
  const file = join(mkdtempSync(join(tmpdir(), "pol-key-")), "key");
  writeFileSync(file, text);
  chmodSync(file, mode);
  return file;
}

function deploy(root, state, env = {}, extra = []) {
  const calls = join(mkdtempSync(join(tmpdir(), "pol-calls-")), "calls");
  writeFileSync(calls, "");
  const r = spawnSync("bash", [SCRIPT, "--checkout", root, ...extra], {
    encoding: "utf8",
    env: { ...process.env, PATH: `${stubs()}:${process.env.PATH}`, CALLS: calls, POLINGUAL_DEPLOY_SKIP_GIT: "1", POLINGUAL_DEPLOY_STATE: state, POLINGUAL_DEPLOY_TRIES: "2", POLINGUAL_DEPLOY_WAIT: "0", POLINGUAL_DEPLOY_KEY_FILE: keyFile(), ...env },
  });
  const log = existsSync(`${calls}.seen`) ? readFileSync(`${calls}.seen`, "utf8").trim().split("\n").map((l) => JSON.parse(l)) : [];
  keyStaysPut(r, log, state);
  return { code: r.status, err: r.stderr, out: r.stdout, calls: readFileSync(calls, "utf8").split("\n"), log };
}

const fresh = () => [checkout({ name: "polingual" }), mkdtempSync(join(tmpdir(), "pol-state-"))];
const promotions = (r) => r.calls.filter((c) => c.startsWith("promote") && c !== STATUS);
const uploads = (r) => r.calls.filter((c) => c.startsWith("deploy --prebuilt"));
const failedId = (state) => readFileSync(join(state, "failed-attempt"), "utf8").match(/^id=(.*)$/m)[1];

const allowedIds = (state) => readFileSync(join(state, "failed-attempt"), "utf8").match(/^allowed=(.*)$/m)[1].split(" ");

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
  const live = allowedIds(state).at(-1);
  const retry = deploy(root, state, { LIVE: live, NEW_ID: "dpl_retry" }, ["--ack-failed", id]);
  assert.equal(retry.code, 0, retry.err);
  assert.equal(retry.calls.filter((c) => c === STATUS).length, 2);
  assert.deepEqual(promotions(retry), ["promote dpl_retry --timeout 3m"]);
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
    if (name === "cli-version" || name === "no-skip-domain") assert.ok(!r.calls.some((c) => /^(link|pull|build)/.test(c)));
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

for (const kind of ["down", "401", "403", "301", "302", "307", "308", "title", "manifest", "fresh", "base", "oldbase", "video"]) {
  test(`${kind} on the new deployment stops before promotion`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { HTTP: `candidate:${kind}` });
    assert.equal(r.code, 1);
    safe(r, false);
    if (/^\d+$/.test(kind)) assert.match(r.err, /not bypassed/);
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
    const record = readFileSync(join(state, "failed-attempt"), "utf8");
    const steps = /uncertain.*Before --ack-failed, run vercel inspect www\.polingual\.com and vercel promote status polingual/;
    assert.match(record, new RegExp(`^next=.*${steps.source}`, "m"));
    if (name !== "promote-kill") assert.match(r.err, steps);
    const refused = deploy(root, state);
    assert.match(refused.err, steps);
    assert.match(refused.err, /do what its next= line says, then pass --ack-failed/);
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
  assert.equal(source.match(/\["vercel", "promote", new, /g).length, 1);
  assert.equal(source.match(/\["vercel", "promote", "status", PROJECT, /g).length, 1);
  assert.equal(source.match(/\["vercel", "promote"/g).length, 2);
  assert.equal(source.match(/vercel_json\("deploy"/g).length, 1);
  const allowed = 'KEY_HEADER = "x-vercel-protection-bypass"\n';
  assert.equal(source.split(allowed).length, 2);
  assert.equal(source.match(/KEY_HEADER/g).length, 2);
  assert.match(source, /return f"\{KEY_HEADER\}: \{self\._value\}\\n"\.encode\(\)/);
  const rest = source.replace(allowed, "");
  assert.doesNotMatch(rest, /protection[\W_]{0,12}bypass/i);
  assert.doesNotMatch(rest, /bypass-cookie|samesitenone|BYPASS_SECRET/i);
  assert.doesNotMatch(rest, /"(alias|rollback|redeploy|rolling-release)"|vercel (alias|rollback|promote |deploy |redeploy)[^f{]*\$|protection-bypass|"--yes"/);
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

const refusals = {
  "missing file": () => join(mkdtempSync(join(tmpdir(), "pol-key-")), "none"),
  symlink: () => {
    const link = join(mkdtempSync(join(tmpdir(), "pol-key-")), "link");
    symlinkSync(keyFile(), link);
    return link;
  },
  "hard link": () => {
    const file = keyFile();
    linkSync(file, join(mkdtempSync(join(tmpdir(), "pol-key-")), "link"));
    return file;
  },
  "group-writable folder": () => {
    const file = keyFile();
    chmodSync(dirname(file), 0o770);
    return file;
  },
  "folder others can write": () => {
    const file = keyFile();
    chmodSync(dirname(file), 0o702);
    return file;
  },
  directory: () => mkdtempSync(join(tmpdir(), "pol-key-")),
  "named pipe": () => {
    const pipe = join(mkdtempSync(join(tmpdir(), "pol-key-")), "pipe");
    spawnSync("mkfifo", ["-m", "600", pipe]);
    return pipe;
  },
  "empty file": () => keyFile(""),
  "short value": () => keyFile(KEY.slice(1)),
  "long value": () => keyFile(`${KEY}a`),
  "long value after a newline": () => keyFile(`${KEY}\n${KEY}`),
  "punctuation": () => keyFile(`${KEY.slice(1)}-`),
  "non-ASCII letter": () => keyFile(`${KEY.slice(2)}é`),
  "extra newline": () => keyFile(`${KEY}\n\n`),
  "carriage return": () => keyFile(`${KEY}\r\n`),
  "file inside the checkout": (root) => {
    const file = join(root, "key");
    writeFileSync(file, KEY, { mode: 0o600 });
    return file;
  },
  "file inside another repo": () => {
    const file = keyFile();
    mkdirSync(join(dirname(file), ".git"));
    return file;
  },
};
for (const mode of [0o640, 0o620, 0o610, 0o604, 0o602, 0o601]) refusals[`mode ${mode.toString(8)}`] = () => keyFile(KEY, mode);

for (const [name, make] of Object.entries(refusals)) {
  test(`check key ${name}: refused before any Vercel command`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { POLINGUAL_DEPLOY_KEY_FILE: make(root) });
    assert.equal(r.code, 1);
    assert.match(r.err, /the check key.*Nothing was built or uploaded/);
    assert.deepEqual(r.calls, [""]);
    assert.ok(!existsSync(join(state, "failed-attempt")));
  });
}

function python(body, env = {}) {
  return spawnSync("python3", ["-B", "-c", `
import os, sys, pathlib, subprocess, tempfile
sys.path.insert(0, ${JSON.stringify(HERE)})
import polingual_release as p
KEY, HOST = ${JSON.stringify(KEY)}, ${JSON.stringify(HOST)}
${body}`], { encoding: "utf8", env: { ...process.env, POLINGUAL_DEPLOY_KEY_FILE: keyFile(), ...env } });
}

test("a check key owned by another user is refused", () => {
  const r = python(`
real = os.geteuid()
os.geteuid = lambda: real + 1
try:
    p.read_key(p.key_path(), pathlib.Path("/nonexistent"))
except p.Stop as e:
    print(e)
`);
  assert.equal(r.stdout, "the check key file belongs to another user\n", r.stderr);
});

test("the default key path is under ~/.config/bucket", () => {
  const home = mkdtempSync(join(tmpdir(), "pol-home-"));
  const r = python(`print(p.key_path())`, { HOME: home, POLINGUAL_DEPLOY_KEY_FILE: "" });
  assert.equal(r.stdout, `${join(home, ".config/bucket/polingual-deploy-check-key")}\n`);
});

test("the key goes to every candidate check and to no live check", () => {
  const [root, state] = fresh();
  const r = deploy(root, state);
  assert.equal(r.code, 0, r.err);
  const curls = r.log.filter((c) => c.cmd === "curl");
  assert.equal(curls.filter((c) => c.sent === HEADER && c.url.startsWith(`https://${HOST}/`)).length, 48);
  assert.equal(curls.filter((c) => c.sent === "" && c.url.startsWith("https://www.polingual.com/")).length, 48);
  assert.equal(curls.length, 96);
});

for (const name of ["other-host", "url-mismatch", "other-project", "returns-old", "preview", "two-new"]) {
  test(`${name}: an unverified deployment gets no request and no key`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, { CASE: name });
    assert.equal(r.log.filter((c) => c.cmd === "curl").length, 0);
  });
}

test("the key refuses every URL except https on the verified host", () => {
  const r = python(`
runs = []
p.subprocess.run = lambda *a, **k: runs.append(a)
key = p.read_key(p.key_path(), pathlib.Path("/nonexistent"))
def refused(url):
    try:
        p.fetch(url, key)
    except p.Stop as e:
        assert KEY not in str(e)
        return True
assert refused("https://" + HOST + "/play")
for bad in ["www.polingual.com", "evil.example.com", HOST + ".evil.com", HOST + "\\n"]:
    try:
        key.allow(bad)
        if bad != HOST: raise SystemExit("allowed " + repr(bad))
    except p.Stop:
        pass
key.allow(HOST)
for url in ["http://" + HOST + "/", "https://www.polingual.com/", "https://polingual-other-team.vercel.app/", "https://" + HOST + ".evil.com/",
            "https://" + HOST + "@evil.com/", "https://x@" + HOST + "/", "https://" + HOST + ":8443/", "https://evil.com/" + HOST, "//" + HOST + "/"]:
    assert refused(url), url
assert runs == [] and KEY not in repr(key) and KEY not in str(key)
print("ok")
`);
  assert.equal(r.stdout, "ok\n", r.stderr);
});

test("keyed requests drop proxy, TLS log and certificate settings", () => {
  const [root, state] = fresh();
  const drop = { HTTPS_PROXY: "http://127.0.0.1:9", https_proxy: "http://127.0.0.1:9", ALL_PROXY: "http://127.0.0.1:9", SSLKEYLOGFILE: "/dev/null", CURL_HOME: "/nonexistent", CURL_CA_BUNDLE: "/nonexistent", SSL_CERT_FILE: "/nonexistent" };
  const r = deploy(root, state, drop);
  assert.equal(r.code, 0, r.err);
  const keyed = r.log.filter((c) => c.cmd === "curl" && c.sent);
  assert.equal(keyed.length, 48);
  for (const c of keyed) {
    for (const name of Object.keys(drop)) assert.ok(!(name in c.env), name);
    assert.equal(c.args[c.args.indexOf("--noproxy") + 1], "*");
  }
});

test("a key echoed in curl errors stays out of output and the record", () => {
  const [root, state] = fresh();
  const r = deploy(root, state, { REFLECT: "1" });
  assert.equal(r.code, 1);
  assert.match(r.err, /did not load/);
  locked(root, state);
});

test("the key is hidden in exception text, output and the saved record", () => {
  const r = python(`
def boom(*a): raise ValueError("header " + KEY)
def fake(a, attempt):
    key = p.read_key(p.key_path(), a.input.parents[2])
    attempt.hide = key.hide
    attempt.record("started " + KEY, url=KEY)
    boom()
p.release = fake
state = pathlib.Path(tempfile.mkdtemp())
code = p.main(["--input", "/nonexistent/polingual/public/input", "--state", str(state), "--site", "https://www.polingual.com", "--commit", "c"])
print(code, (state / "failed-attempt").read_text())
`);
  assert.match(r.stdout, /^1 /, r.stderr);
  assert.match(r.stdout, /url=\[check key\]/);
  assert.match(r.stderr, /unexpected ValueError: header \[check key\]/);
  assert.ok(!`${r.stdout}${r.stderr}`.includes(KEY));
});

test("a timed out keyed request says nothing about the key and writes no file", () => {
  const tmp = mkdtempSync(join(tmpdir(), "pol-tmp-"));
  const r = python(`
def slow(args, **kw): raise subprocess.TimeoutExpired(args, kw["timeout"], output=kw["input"])
p.subprocess.run = slow
key = p.read_key(p.key_path(), pathlib.Path("/nonexistent"))
key.allow(HOST)
p.fetch("https://" + HOST + "/play", key)
`, { TMPDIR: tmp });
  assert.match(r.stderr, /Stop: curl -q timed out/);
  assert.ok(!`${r.stdout}${r.stderr}`.includes(KEY));
  assert.deepEqual(readdirSync(tmp), []);
});

const SERVER = String.raw`
import http.server, json, ssl, sys
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        with open(sys.argv[3], "a") as f: f.write(json.dumps([self.headers["Host"], self.path, dict(self.headers)]) + "\n")
        moved = self.path == "/moved"
        self.send_response(302 if moved else 200)
        if moved: self.send_header("Location", "https://www.polingual.com/stolen")
        self.send_header("Set-Cookie", "a=b")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")
    def log_message(self, *a): pass
s = http.server.HTTPServer(("127.0.0.1", 0), H)
c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
c.load_cert_chain(sys.argv[1], sys.argv[2])
s.socket = c.wrap_socket(s.socket, server_side=True)
print(s.server_port, flush=True)
s.serve_forever()
`;

test("real curl sends the key once, follows no redirect and ignores the user config", async () => {
  const dir = mkdtempSync(join(tmpdir(), "pol-tls-"));
  const [cert, priv, seen] = ["cert", "priv", "seen"].map((f) => join(dir, f));
  const made = spawnSync("openssl", ["req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-keyout", priv, "-out", cert, "-subj", "/CN=test", "-addext", `subjectAltName=DNS:${HOST},DNS:www.polingual.com`]);
  assert.equal(made.status, 0);
  const curl = spawnSync("which", ["curl"], { encoding: "utf8" }).stdout.trim();
  writeFileSync(seen, "");
  const server = spawn("python3", ["-c", SERVER, cert, priv, seen], { stdio: ["ignore", "pipe", "inherit"] });
  try {
    const port = (await new Promise((done) => server.stdout.once("data", done))).toString().trim();
    const bin = join(dir, "bin");
    mkdirSync(bin);
    writeFileSync(join(bin, "curl"), `#!/usr/bin/env bash\nfirst="$1"; shift\nexec ${curl} "$first" --cacert ${cert} --connect-to ::127.0.0.1:${port} "$@"\n`);
    chmodSync(join(bin, "curl"), 0o755);
    writeFileSync(join(dir, ".curlrc"), 'location\nlocation-trusted\nheader = "x-from-config: 1"\n');
    const r = python(`
key = p.read_key(p.key_path(), pathlib.Path("/nonexistent"))
key.allow(HOST)
print(p.fetch("https://" + HOST + "/page", key))
print(p.fetch("https://" + HOST + "/moved", key)[0])
try:
    p.fetch_ok("https://" + HOST + "/moved", key)
except p.Stop as e:
    print(e)
print(p.fetch("https://www.polingual.com/live"))
`, { PATH: `${bin}:${process.env.PATH}`, HOME: dir, HTTPS_PROXY: "", https_proxy: "", ALL_PROXY: "" });
    assert.match(r.stdout, /^\('200', b'ok'\)\n302\n.*returned 302.*not bypassed\n\('200', b'ok'\)\n$/, r.stderr);
    assert.ok(!`${r.stdout}${r.stderr}`.includes(KEY));
    const got = readFileSync(seen, "utf8").trim().split("\n").map((l) => JSON.parse(l));
    assert.deepEqual(got.map(([host, path]) => [host, path]), [[HOST, "/page"], [HOST, "/moved"], [HOST, "/moved"], ["www.polingual.com", "/live"]]);
    for (const [host, , headers] of got) {
      const names = Object.keys(headers).map((h) => h.toLowerCase());
      assert.equal(headers["x-vercel-protection-bypass"], host === HOST ? KEY : undefined);
      assert.ok(!names.includes("cookie") && !names.includes("x-from-config") && !names.includes("x-vercel-set-bypass-cookie"));
    }
    for (const f of files(dir)) assert.ok(f === seen || !readFileSync(f, "utf8").includes(KEY));
  } finally {
    server.kill();
  }
});

test("the real release hides the key in its saved record and errors", () => {
  const r = python(`
p.check_cli = lambda: None
p.check_ack = lambda *a: None
p.list_deployments = lambda: {"dpl_old": {}}
p.live_id = lambda site: "dpl_old"
def boom(*a, **k): raise ValueError("header " + KEY)
p.vercel_json = boom
state = pathlib.Path(tempfile.mkdtemp())
code = p.main(["--input", "/nonexistent/polingual/public/input", "--state", str(state), "--site", "https://www.polingual.com", "--commit", "c"])
print(code, (state / "failed-attempt").read_text())
`);
  assert.match(r.stdout, /^1 /, r.stderr);
  assert.match(r.stdout, /^reason=unexpected ValueError: header \[check key\]$/m);
  assert.match(r.stderr, /unexpected ValueError: header \[check key\]/);
  assert.ok(!`${r.stdout}${r.stderr}`.includes(KEY));
});

const stages = {
  "before promotion": [{ CASE: "deploy-error" }, ["dpl_old"]],
  "uncertain promotion": [{ CASE: "promote-queued" }, ["dpl_old", NEW]],
  "killed promotion": [{ CASE: "promote-kill" }, ["dpl_old", NEW]],
  "after promotion": [{ HTTP: "live:title" }, [NEW]],
};
for (const [name, [env, allowed]] of Object.entries(stages)) {
  test(`ack after a failure in stage "${name}" accepts only ${allowed.join(" or ")}`, () => {
    for (const live of ["dpl_old", NEW, "dpl_older"]) {
      const [root, state] = fresh();
      deploy(root, state, env);
      assert.deepEqual(allowedIds(state), allowed);
      const before = readFileSync(join(state, "failed-attempt"), "utf8");
      const r = deploy(root, state, { LIVE: live, NEW_ID: "dpl_retry" }, ["--ack-failed", failedId(state)]);
      if (allowed.includes(live)) assert.equal(r.code, 0, r.err);
      else {
        refusedAck(r, state, before);
        assert.match(r.err, /the failed attempt allows only/);
      }
    }
  });
}

function refusedAck(r, state, before) {
  assert.equal(r.code, 1);
  assert.ok(!r.calls.some((c) => /^(link|pull|build|deploy --prebuilt)/.test(c)));
  assert.deepEqual(promotions(r), []);
  assert.equal(readFileSync(join(state, "failed-attempt"), "utf8"), before);
}

for (const [name, env] of Object.entries({
  ...Object.fromEntries(["error", "error-none", "pending", "rolling", "recent", "empty", "near"].map((s) => [`promote status ${s}`, { STATUS: s }])),
  "live check fails": { CASE: "live-error" },
  "live check has no id": { CASE: "domain-unknown" },
})) {
  test(`ack is refused when ${name}`, () => {
    const [root, state] = fresh();
    deploy(root, state, { CASE: "promote-queued" });
    const before = readFileSync(join(state, "failed-attempt"), "utf8");
    refusedAck(deploy(root, state, env, ["--ack-failed", failedId(state)]), state, before);
  });
}

for (const [name, edit] of Object.entries({
  missing: (t) => t.replace(/^allowed=.*\n/m, ""),
  empty: (t) => t.replace(/^allowed=.*$/m, "allowed="),
  invalid: (t) => t.replace(/^allowed=.*$/m, "allowed=dpl_old *"),
})) {
  test(`ack is refused when the record's allowed line is ${name}`, () => {
    const [root, state] = fresh();
    deploy(root, state, { CASE: "promote-queued" });
    const before = edit(readFileSync(join(state, "failed-attempt"), "utf8"));
    writeFileSync(join(state, "failed-attempt"), before);
    const r = deploy(root, state, {}, ["--ack-failed", failedId(state)]);
    refusedAck(r, state, before);
    assert.match(r.err, /does not say which deployment may be live/);
  });
}

for (const env of [{ STATUS: "late" }, { CASE: "live-late" }]) {
  test(`${JSON.stringify(env)}: a change during the build stops the retry before the upload`, () => {
    const [root, state] = fresh();
    deploy(root, state, { CASE: "promote-queued" });
    const before = readFileSync(join(state, "failed-attempt"), "utf8");
    const r = deploy(root, state, env, ["--ack-failed", failedId(state)]);
    assert.equal(r.code, 1);
    assert.ok(r.calls.some((c) => c.startsWith("build")));
    assert.equal(uploads(r).length, 0);
    assert.equal(readFileSync(join(state, "failed-attempt"), "utf8"), before);
  });
}

test("ids and hosts with a trailing newline are refused", () => {
  const r = python(`
for made in [{"id": "dpl_new\\n", "url": HOST}, {"id": "dpl_new", "url": HOST + "\\n"}]:
    try:
        p.identify(made, {}, 0)
    except p.Stop as e:
        print(e)
`);
  assert.equal(r.stdout, "deploy output has no deployment id\ndeploy output has no polingual deployment URL\n", r.stderr);
});

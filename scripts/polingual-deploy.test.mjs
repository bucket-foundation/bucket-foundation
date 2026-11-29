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

const URL_NEW = "https://polingual-new1-team.vercel.app";

function stubs() {
  const bin = mkdtempSync(join(tmpdir(), "pol-bin-"));
  const put = (name, body) => {
    writeFileSync(join(bin, name), `#!/usr/bin/env bash\n${body}`);
    chmodSync(join(bin, name), 0o755);
  };
  put("free", 'echo "Mem: 60 1 1 1 1 40"\n');
  put("vercel", `echo "$*" >> "$CALLS"
case "$1" in
  pull) mkdir -p .vercel; echo '{"projectName": "polingual"}' > .vercel/project.json ;;
  build) mkdir -p .vercel/output/static; echo "play/tv" > .vercel/output/config.json; cp -r public/. .vercel/output/static/
    cp public/input/manifest.json "$CALLS.manifest"
    [ -z "\${BUILD_HOOK:-}" ] || eval "$BUILD_HOOK" ;;
  deploy) [ "\${DEPLOY:-ok}" != kill ] || { kill -9 "$PPID"; exit 1; }; [ "\${DEPLOY:-ok}" != fail ] || exit 1; [ "\${DEPLOY:-ok}" = nourl ] || echo "${URL_NEW}" ;;
  inspect) [ "\${INSPECT:-ok}" != fail ] || exit 1; [ "\${INSPECT:-ok}" = other ] || echo "www.polingual.com" ;;
  promote) [ "\${PROMOTE:-ok}" != fail ] || exit 1 ;;
esac
`);
  put("curl", `for u; do :; done
echo "curl $u" >> "$CALLS"
case "$u" in
  */play) echo "<title>\${TITLE:-Polingual}</title>" ;;
  *deploy=*) [ "\${LIVE:-ok}" = fresh-old ] && echo old || cat "$CALLS.manifest" ;;
  *) [ "\${LIVE:-ok}" = down ] && exit 22; [ "\${LIVE:-ok}" = old ] && echo old || cat "$CALLS.manifest" ;;
esac
`);
  return bin;
}

function deploy(root, state, env = {}, extra = []) {
  const calls = join(mkdtempSync(join(tmpdir(), "pol-calls-")), "calls");
  writeFileSync(calls, "");
  const r = spawnSync("bash", [SCRIPT, "--checkout", root, ...extra], {
    encoding: "utf8",
    env: { ...process.env, PATH: `${stubs()}:${process.env.PATH}`, CALLS: calls, POLINGUAL_DEPLOY_SKIP_GIT: "1", POLINGUAL_DEPLOY_STATE: state, ...env },
  });
  return { code: r.status, err: r.stderr, out: r.stdout, calls: readFileSync(calls, "utf8") };
}

const fresh = () => [checkout({ name: "polingual" }), mkdtempSync(join(tmpdir(), "pol-state-"))];
const neverRestores = (r) => {
  assert.doesNotMatch(r.calls, /rollback|^ls /m);
  for (const line of r.calls.split("\n").filter((l) => l.startsWith("promote"))) assert.equal(line, `promote ${URL_NEW} --yes`);
};

test("a good deploy writes the stamp and checks both manifest URLs", () => {
  const [root, state] = fresh();
  const r = deploy(root, state);
  assert.equal(r.code, 0, r.err);
  assert.ok(existsSync(join(state, "last")));
  assert.ok(!existsSync(join(state, "failed-attempt")));
  assert.equal(r.calls.match(/input\/manifest\.json/g).length, 2);
  neverRestores(r);
  assert.match(deploy(root, state).err, /one a day/);
});

for (const [name, env] of Object.entries({
  "deploy error": { DEPLOY: "fail" }, "no URL": { DEPLOY: "nourl" }, "inspect error": { INSPECT: "fail" },
  "promote error": { INSPECT: "other", PROMOTE: "fail" }, "wrong title": { TITLE: "Other" },
  "old manifest": { LIVE: "old" }, "old fresh manifest": { LIVE: "fresh-old" }, "manifest down": { LIVE: "down" },
})) {
  test(`${name}: stops, never rolls back, and a retry needs the exact id`, () => {
    const [root, state] = fresh();
    const r = deploy(root, state, env);
    assert.equal(r.code, 1);
    neverRestores(r);
    assert.ok(!existsSync(join(state, "last")));
    const id = readFileSync(join(state, "failed-attempt"), "utf8").match(/^id=(.*)$/m)[1];
    for (const extra of [[], ["--hotfix"], ["--ack-failed", "wrong"]]) {
      const again = deploy(root, state, {}, extra);
      assert.equal(again.code, 1);
      assert.match(again.err, /did not finish/);
      assert.equal(again.calls, "");
    }
    assert.equal(deploy(root, state, {}, ["--ack-failed", id]).code, 0);
    assert.ok(!existsSync(join(state, "failed-attempt")));
  });
}

test("an acknowledged retry that fails again gets a new id", () => {
  const [root, state] = fresh();
  deploy(root, state, { TITLE: "Other" });
  const read = () => readFileSync(join(state, "failed-attempt"), "utf8").match(/^id=(.*)$/m)[1];
  const first = read();
  deploy(root, state, { TITLE: "Other" }, ["--ack-failed", first]);
  assert.notEqual(read(), first);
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
    assert.doesNotMatch(r.calls, /^deploy/m);
    assert.ok(!existsSync(join(state, "failed-attempt")) && !existsSync(join(state, "last")));
  });
}

test("a checkout without its bases, check or root packages stops before the build", () => {
  for (const breakIt of [(r) => rmSync(join(r, "polingual/public/input"), { recursive: true }), (r) => rmSync(join(r, "polingual/scripts/input_static_check.py")), (r) => rmSync(join(r, "node_modules"), { recursive: true })]) {
    const [root, state] = fresh();
    breakIt(root);
    const r = deploy(root, state);
    assert.equal(r.code, 1);
    assert.equal(r.calls, "");
  }
});

test("a run killed during the upload blocks the next run", () => {
  const [root, state] = fresh();
  const bin = stubs();
  const stub = readFileSync(join(bin, "vercel"), "utf8");
  writeFileSync(join(bin, "vercel"), stub.replace("  deploy) ", '  deploy) kill -9 "$DEPLOY_PID"; sleep 1; exit 1 ;;\n  unused) '));
  const calls = join(mkdtempSync(join(tmpdir(), "pol-calls-")), "calls");
  const r = spawnSync("bash", ["-c", 'export DEPLOY_PID=$$; exec bash "$0" --checkout "$1"', SCRIPT, root], {
    encoding: "utf8",
    env: { ...process.env, PATH: `${bin}:${process.env.PATH}`, CALLS: calls, POLINGUAL_DEPLOY_SKIP_GIT: "1", POLINGUAL_DEPLOY_STATE: state },
  });
  assert.equal(r.signal, "SIGKILL");
  assert.match(readFileSync(join(state, "failed-attempt"), "utf8"), /did not finish/);
  const again = deploy(root, state);
  assert.equal(again.code, 1);
  assert.equal(again.calls, "");
});

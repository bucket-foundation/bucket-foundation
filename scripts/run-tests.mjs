import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");

const EXCLUDED = {
  "scripts/test-permanence.ts": "dry run against Base Sepolia and Irys devnet",
  "scripts/test-research-os-evidence-worker-live.ts": "needs the live evidence worker, run by test:evidence-live",
  "scripts/test-research-route.ts": "excluded from tsconfig and from every suite",
};

const SUITES = {
  unit: {
    files: [
      "scripts/test-kruse-token.ts",
      "scripts/test-auth-paths.ts",
      "scripts/test-auth-callback.ts",
      "scripts/test-session-persist.ts",
      "scripts/test-sign-in-gate.ts",
      "scripts/test-guest-entry.ts",
      "scripts/test-depth-ladder-counts.ts",
      "scripts/test-research-statement.ts",
      "scripts/test-research-maps.ts",
      "scripts/test-research-figures.ts",
      "scripts/test-research-maps-corpus.ts",
      "scripts/test-research-host.ts",
      "scripts/test-research-impact-registry.ts",
      "scripts/test-waitlist.ts",
      "scripts/test-download.ts",
      "scripts/test-download-serve.ts",
      "scripts/test-capture.ts",
      "scripts/test-waitlist-supabase.ts",
      "scripts/test-download-demo.ts",
      "scripts/test-download-release.ts",
      "scripts/test-download-device.ts",
      "scripts/test-site-chrome.ts",
      "scripts/test-daily-theme.ts",
      "scripts/test-content-pages.ts",
      "scripts/test-routes.ts",
    "scripts/test-account-pill.ts",
      "scripts/test-site-zoom-pane.ts",
      "scripts/test-sitemap-routes.ts",
      "scripts/test-heritage-link.ts",
      "scripts/test-share-links.ts",
      "scripts/test-lang-tile-readings.ts",
      "scripts/test-lang-milestones.ts",
      "scripts/test-seo-noindex.ts",
      "scripts/test-workspace-tabs.ts",
      "scripts/test-cross-language-options.ts",
      "scripts/test-canon-branch-status.ts",
      "scripts/test-download-install.ts",
      "scripts/test-download-install-v3.ts",
      "scripts/test-download-release-v2.ts",
      "scripts/test-whats-new-email.ts",
      "scripts/test-explore-canon-drive-build.mjs",
      "scripts/test-waitlist-invites.ts",
      "scripts/test-watch.ts",
      "scripts/test-academy-{engine,question-types,question-overlay,locale-number,diagnostic,assess,mastery,tutor-route,tutor-client,answer-guard,events,grip-sphere,prereq-path,listen-input,lang-systems,session-mix,placement-cefr,lang-script,lang-systems-sync,flag-misses,lang-data,lang-audio,lang-memory,learn-log,learner-model,exposure-replay,input-selector,input-sets,input-stage,input-mix,input-experiment,experiment-server,yes-no-test,cognate-coverage,lang-layout,replay,review-log,review-sync,device-auth,session,sync-hosted,groups,group-shares,group-name-route,lobbies,lobby-bots,lobby-tiles,lobby-duel,lobby-race,flag-tiles,forehead,voice-atlas,babel,shift,word-snake,lobby-handles,lobby-report,lobby-teach,lobby-trivia,lobby-routes,apns,fcm,streak-reminder,review-demo,translation-report,progress-guard,progress-route,card-merge,progress-metric,lobby-again,polyboard,outcomes,duo,certgraph,certgraph-explorer,certgraph-coverage,cert-pages,occupations}.ts",
      "scripts/test-academy-fsrs-lean-bounds.ts",
      "scripts/test-academy-fsrs-fit.ts",
      "scripts/test-academy-delete-account.ts",
      "scripts/test-academy-lobby-erase.ts",
      "scripts/test-academy-profile-names.ts",
      "scripts/test-academy-apple-token.ts",
      "scripts/test-academy-google.ts",
      "scripts/test-apple-requeue-route.ts",
      "scripts/test-photon-means-like.ts",
      "scripts/test-plain-words-demo.ts",
      "scripts/test-application-glosses.mjs",
      "scripts/test-opensources-index.mjs",
      "scripts/test-teach-es-map.mjs",
      "scripts/test-teach-gate.ts",
      "scripts/test-research-agent-route.ts",
      "scripts/test-llm-daily-limit.ts",
      "scripts/test-canon-allbranch-index.ts",
      "scripts/test-canon-embeddings.ts",
      "scripts/test-canon-search-parity.ts",
      "scripts/test-canon-route-parity.ts",
      "scripts/test-canon-rank-lean-order.ts",
      "scripts/test-canon-explorer-{projections,url}.ts",
      "scripts/test-explore-*.ts",
      "scripts/test-canon-untouched.ts",
      "scripts/test-tutor-provider.ts",
      "scripts/test-llm-contract.ts",
      "scripts/test-mcp-route.ts",
      "scripts/test-research-os-{dedup,merge-actions,work-quiz,work-quiz-limits,work-quiz-space,work-quiz-sampler,work-quiz-language,work-quiz-route,work-quiz-page,work-quiz-resources,learn-gate,parent-consent}.ts",
      "scripts/test-no-hetzner-defaults.ts",
      "scripts/test-beads-export.mjs",
      "scripts/test-report-record.mjs",
      "scripts/test-whats-new.mjs",
      "scripts/test-whats-new-api.ts",
      "scripts/test-whats-new-publish.ts",
      "scripts/test-whats-new-page.ts",
      "scripts/test-whats-new-timeline.ts",
      "scripts/test-whats-new-images.ts",
      "scripts/test-release-signing.mjs",
      "scripts/test-solver-gap-backtest-numbers.mjs",
      "scripts/test-provenance-packet.ts",
      "scripts/test-polingual-deck.ts",
      "scripts/test-polingual-lookup.ts",
      "scripts/test-polingual-checkout.ts",
      "scripts/test-polingual-lifetime-revoke.ts",
      "scripts/test-polingual-trial-used.ts",
      "scripts/test-play-billing.ts",
      "scripts/test-polingual-gift.ts",
      "scripts/test-deck-catalog-route.ts",
      "scripts/test-brand-pick.ts",
      "scripts/test-beta-tracking.ts",
      "scripts/test-app-store-notifications.ts",
      "scripts/test-beta-experiments.ts",
      "scripts/test-growth-dashboard.ts",
      "scripts/test-growth-revenue.ts",
      "scripts/test-admin-dashboard.ts",
      "scripts/test-admin-polingual-ops.ts",
      "scripts/test-beta-readout.ts",
    ],
    commands: [
      ["python3", "-m", "unittest", "_intake/solver-gap-engine/tests/test_watch.py"],
      ["python3", "scripts/academy/deck_voice.py"],
      ["python3", "scripts/academy/check_keys.py"],
      ["python3", "scripts/academy/check_units.py"],
      ["python3", "-m", "unittest", "scripts/academy/test_check_units.py"],
      ["python3", "-m", "unittest", "apple/AppStore/test_revenue_reports.py"],
      ["bash", "scripts/test-release-install-linux.sh"],
      ["python3", "-m", "unittest", "scripts/canon-explorer/test_embed.py"],
      ["python3", "-m", "unittest", "scripts/test_opensources_libretexts_page_audit.py"],
      ["python3", "scripts/canon-explorer/embed.py", "--check"],
      ["python3", "-m", "unittest", "tools/learning-corpus/test_build.py", "tools/learning-corpus/test_check_refs.py", "tools/learning-abstracts/test_fetch.py", "scripts/photon/test_build_deck_slice.py"],
      ["python3", "-m", "unittest", "services/photon-api/test_server.py", "services/photon-api/test_pg_migration.py"],
      ["node", "--test", "polingual/scripts/render_pins.test.mjs"],
      ["node", "--test", "scripts/brand/build-tokens.test.mjs"],
    ],
  },
  db: {
    files: ["scripts/test-research-os-*-db.ts", "scripts/test-academy-review-log-db.ts", "scripts/test-academy-devices-db.ts", "scripts/test-academy-device-sync-db.ts", "scripts/test-academy-mobile-sync-db.ts", "scripts/test-lobby-guest-revoked-db.ts", "scripts/test-research-os-{evidence-append,connections-paging,access-paging,read-access-routes,evidence-route-access}.ts"],
  },
  "research-os": {
    files: [
      "scripts/test-research-os-*.ts",
      "scripts/research-os/ingest/test-*.ts",
      "scripts/test-canon-*signoff.ts",
      "scripts/test-code-citations.mjs",
      "scripts/test-site-reveal-fallback.ts",
      "scripts/test-site-github-button.ts",
      "scripts/test-migration-versions.ts",
      "scripts/test-research-tools-routes.ts",
    ],
    exclude: [
      "scripts/test-research-os-{dedup,merge-actions,work-quiz,work-quiz-limits,work-quiz-space,work-quiz-sampler,work-quiz-language,work-quiz-route,work-quiz-page,work-quiz-resources,learn-gate,parent-consent}.ts",
      "scripts/test-research-os-*-db.ts", "scripts/test-research-os-{evidence-append,connections-paging,access-paging,read-access-routes,evidence-route-access}.ts",
    ],
    commands: [
      ["node", "scripts/check-code-citations.mjs"],
      ["npm", "run", "test:polingual-roots"],
      ["npm", "run", "test:nsm-exponents"],
      ["python3", "-m", "unittest", "scripts/research-os/test_history_span_golden.py"],
    ],
  },
};

const TEST_FILE = /(^|\/)test-[^/]*\.(ts|mjs)$/;

function walk(dir) {
  return fs.readdirSync(path.join(ROOT, dir), { withFileTypes: true }).flatMap((e) => {
    const rel = `${dir}/${e.name}`;
    if (e.isDirectory()) return e.name === "node_modules" || rel === "scripts/lib" ? [] : walk(rel);
    return [rel];
  });
}

function expandBraces(pattern) {
  const m = /\{([^}]*)\}/.exec(pattern);
  if (!m) return [pattern];
  return m[1].split(",").flatMap((alt) => expandBraces(pattern.slice(0, m.index) + alt + pattern.slice(m.index + m[0].length)));
}

function toRegex(pattern) {
  const body = pattern
    .split("**/")
    .map((part) => part.replace(/[.+^$()|[\]\\]/g, "\\$&").replace(/\*/g, "[^/]*").replace(/\?/g, "[^/]"))
    .join("(?:[^/]+/)*");
  return new RegExp(`^${body}$`);
}

function match(patterns, files) {
  const res = patterns.flatMap(expandBraces).map(toRegex);
  return files.filter((f) => res.some((r) => r.test(f)));
}

function resolveSuites(allFiles) {
  const tests = allFiles.filter((f) => TEST_FILE.test(f));
  const out = {};
  for (const [name, suite] of Object.entries(SUITES)) {
    const excluded = new Set(match(suite.exclude ?? [], tests));
    const files = match(suite.files, tests).filter((f) => !excluded.has(f) && !EXCLUDED[f]).sort();
    for (const pattern of suite.files.flatMap(expandBraces)) {
      if (match([pattern], tests).length === 0) throw new Error(`suite ${name}: ${pattern} matches no test file`);
    }
    out[name] = { files, commands: suite.commands ?? [] };
  }
  return { tests, suites: out };
}

function orphanCheck(tests, suites) {
  const owner = new Map();
  const problems = [];
  for (const [name, suite] of Object.entries(suites)) {
    for (const f of suite.files) {
      if (owner.has(f)) problems.push(`${f} is in both ${owner.get(f)} and ${name}`);
      owner.set(f, name);
    }
  }
  for (const f of Object.keys(EXCLUDED)) {
    if (!tests.includes(f)) problems.push(`excluded file ${f} does not exist`);
  }
  for (const f of tests) {
    if (!owner.has(f) && !EXCLUDED[f]) problems.push(`${f} is in no suite and not excluded`);
  }
  return problems;
}

const ESM_TS = new Set(["scripts/test-provenance-packet.ts"]);
const TSX = "tsx@4.21.0";

function stepFor(file) {
  if (file.endsWith(".mjs")) return { argv: [process.execPath, "--test", file], env: {} };
  if (ESM_TS.has(file)) return { argv: ["npx", "--yes", TSX, "--test", file], env: {} };
  return {
    argv: [
      process.execPath,
      path.join(ROOT, "node_modules/ts-node/dist/bin.js"),
      "-r",
      "tsconfig-paths/register",
      "--compiler-options",
      JSON.stringify({ module: "commonjs", baseUrl: ".", jsx: "react-jsx" }),
      file,
    ],
    env: { TS_NODE_BASEURL: "./", TS_NODE_IGNORE: "(?:^|/)node_modules/,\\.mjs$" },
  };
}

function runStep(label, argv, env) {
  process.stdout.write(`\n>>> ${label}\n`);
  const r = spawnSync(argv[0], argv.slice(1), { cwd: ROOT, stdio: "inherit", env: { ...process.env, ...env } });
  return r.status === 0 && r.signal === null;
}

function parseArgs(argv) {
  const suites = [];
  let list = false;
  let check = false;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--suite") suites.push(argv[++i]);
    else if (argv[i] === "--list") list = true;
    else if (argv[i] === "--check") check = true;
    else throw new Error(`unknown argument ${argv[i]}`);
  }
  return { suites, list, check };
}

function main() {
  const { suites: wanted, list, check } = parseArgs(process.argv.slice(2));
  const { tests, suites } = resolveSuites(walk("scripts"));
  const problems = orphanCheck(tests, suites);
  if (problems.length > 0) {
    for (const p of problems) process.stderr.write(`run-tests: ${p}\n`);
    process.exit(1);
  }
  if (check) {
    process.stdout.write(`run-tests: ${tests.length} test files, every one in a suite or excluded\n`);
    return;
  }
  for (const name of wanted) {
    if (!suites[name]) throw new Error(`unknown suite ${name}; known: ${Object.keys(suites).join(", ")}`);
  }
  if (wanted.length === 0) throw new Error("pass --suite <name>, --list or --check");
  if (list) {
    for (const name of wanted) {
      for (const f of suites[name].files) process.stdout.write(`${name}\t${f}\n`);
      for (const c of suites[name].commands) process.stdout.write(`${name}\t${c.join(" ")}\n`);
    }
    return;
  }
  for (const name of wanted) {
    const { files, commands } = suites[name];
    for (const f of files) {
      const { argv, env } = stepFor(f);
      if (!runStep(f, argv, env)) {
        process.stderr.write(`\nrun-tests: ${name} failed at ${f}\n`);
        process.exit(1);
      }
    }
    for (const c of commands) {
      if (!runStep(c.join(" "), c, {})) {
        process.stderr.write(`\nrun-tests: ${name} failed at ${c.join(" ")}\n`);
        process.exit(1);
      }
    }
    process.stdout.write(`\nrun-tests: ${name} passed, ${files.length} files and ${commands.length} commands\n`);
  }
}

try {
  main();
} catch (e) {
  process.stderr.write(`run-tests: ${e instanceof Error ? e.message : String(e)}\n`);
  process.exit(1);
}

#!/usr/bin/env node
// lesson-lint — checks course material against docs/style/ste-profile.md.
//
//   node tools/lesson-lint.mjs                     # all lessons
//   node tools/lesson-lint.mjs lessons/0001-*.html # named files
//   node tools/lesson-lint.mjs --warnings          # show WARN as well as ERROR
//   node tools/lesson-lint.mjs --json <files>      # machine-readable report on stdout
//
// File kinds: lessons (*.html), wiki notes (*.md) and Archify explainer drafts
// (*.archify.md). A draft is read with Archify's grammar: directive lines,
// diagram rows and code fences are not prose; callout, steps, prose,
// comparison and facts rows are. The lesson-only rules (word budget, diagrams,
// preamble, <dfn>, list shape) do not apply to drafts.
//
// ERROR fails the build (exit 1). WARN never does: those rules are heuristic,
// or the profile marks them as needing judgment. Every finding names its rule id.
//
// The rule data and checks live in tools/lib/prose-lint.mjs, one copy for
// every caller. Tests: node --test tools/test/*.test.mjs
//
// No dependencies. Node 18+.

import { readdirSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { lint, loadTermRegistry } from "./lib/prose-lint.mjs";

const ROOT = resolve(process.argv[1], "..", "..");
const args = process.argv.slice(2);
const SHOW_WARN = args.includes("--warnings") || args.includes("-w");
const JSON_OUT = args.includes("--json");
const files = args.filter((a) => !a.startsWith("-"));


// ---------------------------------------------------------------- reporting

function targets() {
  if (files.length) return files.map((f) => resolve(f));
  const dir = join(ROOT, "lessons");
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((f) => f.endsWith(".html")).sort().map((f) => join(dir, f));
}

const registry = loadTermRegistry(ROOT);
const list = targets();
if (!list.length) {
  console.error("lesson-lint: no files to check");
  process.exit(2);
}

let errors = 0;
let warnings = 0;

if (JSON_OUT) {
  const results = list.map((path) => lint(path, registry));
  const count = (sev) => results.reduce((n, r) => n + r.findings.filter((f) => f.sev === sev).length, 0);
  errors = count("ERROR");
  warnings = count("WARN");
  const files = results.map((r) => ({
    path: r.path,
    totalWords: r.totalWords,
    findings: r.findings.filter((f) => SHOW_WARN || f.sev === "ERROR"),
  }));
  console.log(JSON.stringify({ errors, warnings, files }, null, 2));
  process.exit(errors ? 1 : 0);
}

for (const path of list) {
  const r = lint(path, registry);
  const errs = r.findings.filter((f) => f.sev === "ERROR");
  const warns = r.findings.filter((f) => f.sev === "WARN");
  errors += errs.length;
  warnings += warns.length;

  const rel = path.replace(ROOT + "\\", "").replace(ROOT + "/", "").replace(/\\/g, "/");
  const verdict = errs.length ? "FAIL" : "pass";
  console.log(`\n${verdict}  ${rel}  (${r.totalWords} words, ${errs.length} errors, ${warns.length} warnings)`);

  const show = SHOW_WARN ? [...errs, ...warns] : errs;
  const byRule = new Map();
  for (const f of show) {
    if (!byRule.has(f.rule)) byRule.set(f.rule, []);
    byRule.get(f.rule).push(f);
  }
  for (const [rule, fs] of [...byRule.entries()].sort()) {
    console.log(`  ${rule}  (${fs.length})`);
    for (const f of fs.slice(0, 6)) {
      console.log(`    ${rel}:${f.line}  ${f.msg}`);
      if (f.quote) console.log(`      > ${f.quote.slice(0, 110).replace(/\s+/g, " ")}`);
    }
    if (fs.length > 6) console.log(`    … ${fs.length - 6} more`);
  }
}

console.log(
  `\n${errors} error(s), ${warnings} warning(s) across ${list.length} file(s).` +
    (SHOW_WARN ? "" : "  Re-run with --warnings to see warnings.")
);
console.log("Rules: docs/style/ste-profile.md   Heuristic rules (SENT-5, SENT-6, semicolons) are WARN only.");
process.exit(errors ? 1 : 0);

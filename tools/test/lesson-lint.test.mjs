// Tests for tools/lesson-lint.mjs, driven through its command line only.
// Run: node --test tools/test/*.test.mjs

import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const HERE = dirname(fileURLToPath(import.meta.url));
const LINTER = join(HERE, "..", "lesson-lint.mjs");
const DRAFTS = join(HERE, "fixtures", "drafts");

function lintJson(...files) {
  const run = spawnSync(process.execPath, [LINTER, "--json", ...files], { encoding: "utf8" });
  return { status: run.status, report: JSON.parse(run.stdout), stderr: run.stderr };
}

const rules = (file) => file.findings.map((f) => `${f.rule}@${f.line}`);

test("a banned word in panel prose is an error on its line", () => {
  const { status, report } = lintJson(join(DRAFTS, "banned-word.archify.md"));
  assert.equal(status, 1);
  assert.deepEqual(rules(report.files[0]), ["BAN-words@10"]);
});

test("directive lines, diagram rows and code fences are not prose", () => {
  const { status, report } = lintJson(join(DRAFTS, "directives-only.archify.md"));
  assert.deepEqual(rules(report.files[0]), []);
  assert.equal(status, 0);
});

test("callout rows and step titles and details are prose; ids and diagram cells are not", () => {
  const { status, report } = lintJson(join(DRAFTS, "prose-directives.archify.md"));
  assert.equal(status, 1);
  assert.deepEqual(rules(report.files[0]), ["SENT-1@19", "BAN-words@15"]);
});

test("a clean draft with lists, a table and citation markers passes", () => {
  const { status, report } = lintJson("--warnings", join(DRAFTS, "clean.archify.md"));
  assert.deepEqual(rules(report.files[0]), []);
  assert.equal(status, 0);
});

test("warnings never fail a draft, and show only with --warnings", () => {
  const quiet = lintJson(join(DRAFTS, "warn-only.archify.md"));
  assert.equal(quiet.status, 0);
  assert.deepEqual(rules(quiet.report.files[0]), []);
  const loud = lintJson("--warnings", join(DRAFTS, "warn-only.archify.md"));
  assert.equal(loud.status, 0);
  assert.deepEqual(rules(loud.report.files[0]), ["SENT-5@3"]);
});

test("em-dashes are counted over the draft's prose only", () => {
  const { status, report } = lintJson(join(DRAFTS, "em-dashes.archify.md"));
  assert.equal(status, 1);
  assert.deepEqual(rules(report.files[0]), ["SENT-8@1"]);
});

// One fixture per mechanical rule. The file name, up to its first dot, lists
// the only rules the file may raise, joined by "+" where one rule cannot fire
// alone (BAN-3's pattern contains a banned word). Any other rule fails it.
test("each rule fixture raises its own rule and nothing else", async (t) => {
  const { readdirSync } = await import("node:fs");
  const dir = join(DRAFTS, "rules");
  for (const name of readdirSync(dir).filter((f) => f.endsWith(".archify.md"))) {
    await t.test(name, () => {
      const { report } = lintJson("--warnings", join(dir, name));
      const raised = [...new Set(report.files[0].findings.map((f) => f.rule))];
      assert.deepEqual(raised.sort(), name.split(".")[0].split("+").sort());
    });
  }
});

test("nested fences, link URLs and rows after a directive's prose are handled", () => {
  const { status, report } = lintJson(join(DRAFTS, "structure-edges.archify.md"));
  assert.deepEqual(rules(report.files[0]), []);
  assert.equal(status, 0);
});

test("answer scope, prose text, callout title and list rows are prose", () => {
  const { status, report } = lintJson(join(DRAFTS, "header-prose.archify.md"));
  assert.equal(status, 1);
  const found = report.files[0].findings.map((f) => `${f.line}:${f.msg}`).sort();
  assert.deepEqual(found, [
    '11:banned word: "transformative"',
    '15:banned word: "streamline"',
    '5:banned word: "leverage"',
    '9:banned word: "robust"',
  ]);
});

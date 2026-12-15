// Tests for tools/meta-summary.mjs, driven through its command line only.
// Run: node --test tools/test/*.test.mjs

import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { createHash } from "node:crypto";

const HERE = dirname(fileURLToPath(import.meta.url));
const TOOL = join(HERE, "..", "meta-summary.mjs");
const FIX = join(HERE, "fixtures", "summary");
const GRAPH = join(FIX, "graph.json");
// sha256 of fixtures/summary/graph.json, computed once with sha256sum.
const GRAPH_SHA = "068f8d9261af05c69d05bc911bd3c9caa3758467760dc598333bd6790b7fd23d";

function run(...args) {
  const r = spawnSync(process.execPath, [TOOL, ...args], { encoding: "utf8" });
  return { status: r.status, stdout: r.stdout, stderr: r.stderr };
}

const scratch = () => mkdtempSync(join(tmpdir(), "meta-summary-"));
const readJson = (p) => JSON.parse(readFileSync(p, "utf8"));

function plan(request) {
  const dir = scratch();
  const out = join(dir, "plan.json");
  const r = run("plan", join(FIX, request), "--graph", GRAPH, "--out", out);
  return { ...r, dir, out };
}

test("plan turns exact-id seeds into one chapter whose panels list nodes and sources", () => {
  const p = plan("request-admission.json");
  assert.equal(p.status, 0, p.stderr);
  const doc = readJson(p.out);
  assert.equal(doc.slug, "graph-admission");
  assert.equal(doc.chapters.length, 1);
  const [chapter] = doc.chapters;
  assert.equal(chapter.phase, 3);
  assert.equal(chapter.draft, `${chapter.id}.archify.md`);
  const nodes = chapter.panels.flatMap((panel) => panel.nodes).sort();
  // The seed and its neighbours over extracted edges; the inferred edge adds nothing.
  assert.deepEqual(nodes, [
    "lab12_interpreter_rungraph",
    "lab12_walker_walktrace",
    "lab12_workflow_graph_admitworkflowgraph",
    "lessons_0017_lesson",
  ]);
  for (const panel of chapter.panels) {
    assert.match(panel.id, /^[a-z0-9-]+$/);
    assert.ok(panel.sources.length > 0);
  }
  const sources = [...new Set(chapter.panels.flatMap((panel) => panel.sources))].sort();
  assert.deepEqual(sources, [
    "hermes-sdk-lab/12-workflow-graph/src/interpreter.ts",
    "hermes-sdk-lab/12-workflow-graph/src/walker.ts",
    "hermes-sdk-lab/12-workflow-graph/src/workflow-graph.ts",
    "lessons/0017-thinking-in-state-graphs.html",
  ]);
});

test("plan records the graph's commit, hash and the queries used", () => {
  const p = plan("request-admission.json");
  const { graph } = readJson(p.out);
  assert.equal(graph.builtAtCommit, "1111111111111111111111111111111111111111");
  assert.equal(graph.sha256, GRAPH_SHA);
  assert.deepEqual(graph.queries, [
    'graphify query "workflow admission" --seed admitWorkflowGraph --depth 1',
  ]);
});

test("a vocabulary token seed resolves through node labels", () => {
  const p = plan("request-walker-token.json");
  assert.equal(p.status, 0, p.stderr);
  const nodes = readJson(p.out).chapters[0].panels.flatMap((panel) => panel.nodes).sort();
  // walkTrace() and its one extracted neighbour; its inferred edge to runGraph() adds nothing.
  assert.deepEqual(nodes, ["lab12_walker_walktrace", "lab12_workflow_graph_admitworkflowgraph"]);
});

// Write a chapter draft the way the skill will: one panel per plan panel,
// anchored with the plan's id. `cites(panel, i)` picks the paths a panel cites.
function writeDraft(planDoc, dir, cites = (panel) => panel.sources) {
  const [chapter] = planDoc.chapters;
  const all = [...new Set(chapter.panels.flatMap((panel) => panel.sources))];
  const id = (path) => `s${all.indexOf(path)}`;
  const lines = [
    `# ${chapter.title} {#${chapter.id}}`,
    "",
    "The graph is admitted before any job runs.",
    "",
    `@answer scope="Lessons 0017-0018"`,
    "@meta locale=en repo_revision=2222222222222222222222222222222222222222",
    ...all.map((path) => `@source ${id(path)} title="${path}" path=${path} lines=1:2`),
  ];
  chapter.panels.forEach((panel, i) => {
    const refs = cites(panel, i).map((path) => `[](source:${id(path)})`).join("");
    lines.push("", `## ${panel.title} {#${panel.id}}`, "", `This panel explains one part.${refs}`);
  });
  writeFileSync(join(dir, chapter.draft), lines.join("\n") + "\n");
  return chapter;
}

function check(p) {
  const r = run("check", p.out, p.dir, "--json");
  return { ...r, report: JSON.parse(r.stdout) };
}

test("check passes a draft whose panels cite only their own sources", () => {
  const p = plan("request-admission.json");
  writeDraft(readJson(p.out), p.dir);
  const { status, report } = check(p);
  assert.deepEqual(report.findings, []);
  assert.equal(status, 0);
});

test("check refuses a panel that cites a source the plan gave another panel", () => {
  const p = plan("request-admission.json");
  const doc = readJson(p.out);
  const last = doc.chapters[0].panels.at(-1);
  const chapter = writeDraft(doc, p.dir, (panel, i) => (i === 0 ? last.sources : panel.sources));
  const { status, report } = check(p);
  assert.equal(status, 1);
  assert.deepEqual(
    report.findings.map((f) => [f.rule, f.panel]),
    [["SCOPE-source", chapter.panels[0].id]]
  );
});

// Stand in for Archify's `finalize explainer`: the chapter HTML and a receipt
// that names its bytes, as graphify-out/explainers/*.finalize-summary.json do.
function finalise(chapter, dir, { status = "pass", bytes = `<html>${chapter.id}</html>` } = {}) {
  const html = join(dir, `${chapter.id}.html`);
  writeFileSync(html, bytes);
  const draft = join(dir, chapter.draft);
  const receipt = {
    schemaVersion: 1, ok: status === "pass", command: "finalize", status, type: "explainer",
    specification: { path: draft, sha256: createHash("sha256").update(readFileSync(draft)).digest("hex") },
    artifact: { path: html, sha256: createHash("sha256").update(bytes).digest("hex"), bytes: bytes.length },
  };
  writeFileSync(join(dir, `${chapter.id}.finalize-summary.json`), JSON.stringify(receipt));
}

function hub(p) {
  const out = join(p.dir, "summary");
  return { ...run("hub", p.out, p.dir, "--out", out), out };
}

test("hub writes a page with the conclusion and a contents list, and the manifest", () => {
  const p = plan("request-admission.json");
  const doc = readJson(p.out);
  const chapter = writeDraft(doc, p.dir);
  finalise(chapter, p.dir);
  const h = hub(p);
  assert.equal(h.status, 0, h.stderr);

  const page = readFileSync(join(h.out, "index.html"), "utf8");
  assert.match(page, /The graph is admitted before any job runs\./);
  for (const panel of chapter.panels) {
    assert.ok(page.includes(`href="../${chapter.id}.html#${panel.id}"`), `no contents link to ${panel.id}`);
  }

  const manifest = readJson(join(h.out, "manifest.json"));
  assert.equal(manifest.slug, "graph-admission");
  assert.deepEqual(manifest.phases, [3]);
  assert.deepEqual(manifest.graph, doc.graph);
  assert.equal(manifest.revision, "2222222222222222222222222222222222222222");
  assert.deepEqual(manifest.lessonsCovered, ["0017"]);
  assert.equal(manifest.chapters.length, 1);
  const [mc] = manifest.chapters;
  assert.equal(mc.file, `../${chapter.id}.html`);
  assert.equal(mc.receipt, `../${chapter.id}.finalize-summary.json`);
  assert.deepEqual(
    mc.panels.map((x) => [x.id, x.nodes, x.sources]),
    chapter.panels.map((x) => [x.id, x.nodes, x.sources])
  );
});

test("hub refuses a missing, failing or mismatched receipt and writes nothing", async (t) => {
  const { existsSync, rmSync, writeFileSync: write } = await import("node:fs");
  const cases = {
    "missing receipt": (chapter, dir) => rmSync(join(dir, `${chapter.id}.finalize-summary.json`)),
    "failing receipt": (chapter, dir) => finalise(chapter, dir, { status: "fail" }),
    "receipt for other bytes": (chapter, dir) => write(join(dir, `${chapter.id}.html`), "<html>edited after finalize</html>"),
  };
  for (const [name, spoil] of Object.entries(cases)) {
    await t.test(name, () => {
      const p = plan("request-admission.json");
      const chapter = writeDraft(readJson(p.out), p.dir);
      finalise(chapter, p.dir);
      spoil(chapter, p.dir);
      const h = hub(p);
      assert.equal(h.status, 1);
      assert.match(h.stderr, /finalize receipt|chapter page/);
      assert.equal(existsSync(h.out), false);
    });
  }
});

test("plan refuses seeds that match no node, with a named error", () => {
  const dir = scratch();
  const req = join(dir, "req.json");
  writeFileSync(req, JSON.stringify({ slug: "none", topic: "Nothing", seeds: ["nosuchthing"], phases: [3], panels: 5 }));
  const out = join(dir, "plan.json");
  const r = run("plan", req, "--graph", GRAPH, "--out", out);
  assert.equal(r.status, 1);
  assert.match(r.stderr, /SEED-none/);
});

test("a diagram spec file and a source= inside a code fence are not citations", () => {
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir);
  const path = join(p.dir, chapter.draft);
  writeFileSync(path, readFileSync(path, "utf8") + [
    "", "@diagram dataflow source=events.dataflow.json", "",
    "```md", "| node | Label | backend | source:nowhere |", "@code id=x source=nowhere", "```", "",
  ].join("\n"));
  const { status, report } = check(p);
  assert.deepEqual(report.findings, []);
  assert.equal(status, 0);
});

test("check refuses a draft that has no heading for a plan panel", () => {
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir);
  const path = join(p.dir, chapter.draft);
  const missing = chapter.panels[1];
  writeFileSync(path, readFileSync(path, "utf8").replace(`{#${missing.id}}`, "{#renamed}"));
  const { status, report } = check(p);
  assert.equal(status, 1);
  const rules = report.findings.map((f) => [f.rule, f.panel]);
  assert.deepEqual(rules.filter(([r]) => r === "PANEL-missing"), [["PANEL-missing", missing.id]]);
});

test("hub refuses a draft edited after finalize, or one that fails check", async (t) => {
  await t.test("draft edited after finalize", () => {
    const p = plan("request-admission.json");
    const chapter = writeDraft(readJson(p.out), p.dir);
    finalise(chapter, p.dir);
    const path = join(p.dir, chapter.draft);
    writeFileSync(path, readFileSync(path, "utf8").replace("is admitted", "was admitted"));
    const h = hub(p);
    assert.equal(h.status, 1);
    assert.match(h.stderr, /RECEIPT-draft/);
  });
  await t.test("draft fails check", () => {
    const p = plan("request-admission.json");
    const doc = readJson(p.out);
    const last = doc.chapters[0].panels.at(-1);
    const chapter = writeDraft(doc, p.dir, (panel, i) => (i === 0 ? last.sources : panel.sources));
    finalise(chapter, p.dir);
    const h = hub(p);
    assert.equal(h.status, 1);
    assert.match(h.stderr, /SCOPE-source/);
  });
});

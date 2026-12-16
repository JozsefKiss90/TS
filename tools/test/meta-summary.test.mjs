// Tests for tools/meta-summary.mjs, driven through its command line only.
// Run: node --test tools/test/*.test.mjs

import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join, relative } from "node:path";
import { cpSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { createHash } from "node:crypto";

const HERE = dirname(fileURLToPath(import.meta.url));
const TOOL = join(HERE, "..", "meta-summary.mjs");
const FIX = join(HERE, "fixtures", "summary");
const GRAPH = join(FIX, "graph.json");
const ROADMAP = join(FIX, "ROADMAP.md");
// sha256 of fixtures/summary/graph.json, computed once with sha256sum.
const GRAPH_SHA = "083281c295f83045fceebc0ffe9e5d4f2f5d422eaab35f7f4439fba53178d09c";
const ADR = "docs/adr/0001-skip-langgraph-js-keep-the-port.md";

function run(...args) {
  const r = spawnSync(process.execPath, [TOOL, ...args], { encoding: "utf8" });
  return { status: r.status, stdout: r.stdout, stderr: r.stderr };
}

const scratch = () => mkdtempSync(join(tmpdir(), "meta-summary-"));
const readJson = (p) => JSON.parse(readFileSync(p, "utf8"));
const git = (dir, ...args) =>
  spawnSync("git", ["-C", dir, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
    "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", ...args], { encoding: "utf8" }).stdout;

// A small repository holding every fixture source at 20 lines, the fixture
// term registry, and one ADR that lesson 0018 cites in its text,
// so the tool can find ADR files and read line ranges at a real revision.
const REPO = (() => {
  const dir = scratch();
  const files = [...new Set(readJson(GRAPH).nodes.map((n) => n.source_file)), ADR];
  for (const f of files) {
    mkdirSync(dirname(join(dir, f)), { recursive: true });
    const body = Array.from({ length: 20 }, (_, i) => `line ${i + 1}`);
    if (f.startsWith("lessons/0018-")) body[4] = `See <a href="../${ADR}">ADR 0001</a>.`;
    writeFileSync(join(dir, f), body.join("\n") + "\n");
  }
  cpSync(join(FIX, "wiki"), join(dir, "wiki"), { recursive: true });
  git(dir, "init", "-q");
  git(dir, "add", ".");
  git(dir, "commit", "-qm", "fixture");
  return dir;
})();
const REV = git(REPO, "rev-parse", "HEAD").trim();

/** Plan a fixture request by file name, or a request object; `graph` may be a path or an object. */
function plan(request, { graph = GRAPH, roadmap = ROADMAP } = {}) {
  const dir = scratch();
  const out = join(dir, "plan.json");
  const file = (name, content) => (writeFileSync(join(dir, name), content), join(dir, name));
  const req = typeof request === "object" ? file("request.json", JSON.stringify(request)) : join(FIX, request);
  if (typeof graph === "object") graph = file("graph.json", JSON.stringify(graph));
  if (roadmap.startsWith("#")) roadmap = file("ROADMAP.md", roadmap);
  const r = run("plan", req, "--graph", graph, "--roadmap", roadmap, "--repo", REPO, "--out", out);
  return { ...r, dir, out };
}

/** The draft up to, not including, the heading of panel `id`. */
const cutAtPanel = (src, id) => src.slice(0, src.lastIndexOf("\n## ", src.indexOf(`{#${id}}`)) + 1);
const firstPanelId = (p) => readJson(p.out).chapters[0].panels[0].id;

const allNodes = (doc) => doc.chapters.flatMap((c) => c.panels.flatMap((p) => p.nodes)).sort();

/** The fixture graph with extra nodes and links. */
function graphWith(nodes = [], links = [], extra = {}) {
  const g = readJson(GRAPH);
  g.nodes.push(...nodes);
  g.links.push(...links.map(([source, target]) => ({ source, target, relation: "calls", confidence: "EXTRACTED" })));
  return { ...g, ...extra };
}
const labNode = (id, file, community) =>
  ({ id, label: id, norm_label: id, file_type: "code", community, source_file: `hermes-sdk-lab/12-workflow-graph/src/${file}` });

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
    "lab12_readme_adr_0001",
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
    ADR,
    "hermes-sdk-lab/12-workflow-graph/README.md",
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
  // "admitWorkflowGraph" matches the label "admitWorkflowGraph()", so it plans the same nodes as the exact id.
  const token = plan({ ...readJson(join(FIX, "request-admission.json")), seeds: ["admitWorkflowGraph"] });
  assert.equal(token.status, 0, token.stderr);
  assert.deepEqual(allNodes(readJson(token.out)), allNodes(readJson(plan("request-admission.json").out)));
});

test("plan refuses a topic with fewer in-scope nodes than the 5-panel minimum", () => {
  // walkTrace() and its one extracted neighbour; its inferred edge to runGraph() adds nothing.
  const r = plan("request-walker-token.json");
  assert.equal(r.status, 1);
  assert.match(r.stderr, /PANELS-range: .*2 in-scope node/);
});

// Write a chapter draft the way the skill will: one panel per plan panel,
// anchored with the plan's id. `cites(panel, i)` picks the paths a panel cites.
function writeDraft(planDoc, dir, cites = (panel) => panel.sources,
  { chapter = planDoc.chapters[0], extra = [], lines: range = "1:2", body = () => "This part shows one step.", tail = [] } = {}) {
  const all = [...new Set([...chapter.panels.flatMap((panel) => panel.sources), ...extra])];
  const id = (path) => `s${all.indexOf(path)}`;
  const lines = [
    `# ${chapter.title} {#${chapter.id}}`,
    "",
    "The graph is admitted before any job runs.",
    "",
    `@answer scope="Lessons 0017-0018"`,
    `@meta locale=en repo_revision=${REV}`,
    ...all.map((path) => `@source ${id(path)} title="${path}" path=${path} lines=${range}`),
  ];
  chapter.panels.forEach((panel, i) => {
    const refs = cites(panel, i).map((path) => `[](source:${id(path)})`).join("");
    lines.push("", `## ${panel.title} {#${panel.id}}`, "", `${body(panel, i)}${refs}`);
  });
  lines.push(...tail);
  writeFileSync(join(dir, chapter.draft), lines.join("\n") + "\n");
  return chapter;
}

function check(p) {
  const r = run("check", p.out, p.dir, "--repo", REPO, "--json");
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
  return { ...run("hub", p.out, p.dir, "--repo", REPO, "--out", out), out };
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
  assert.equal(manifest.revision, REV);
  // Every shipped lesson in scope, whether or not a panel cites it, so staleness sees new ones.
  assert.deepEqual(manifest.lessonsCovered, ["0017", "0018"]);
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
  const r = plan({ slug: "none", topic: "Nothing", seeds: ["nosuchthing"], phases: [3], panels: 5 });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /SEED-none/);
});

test("a diagram spec file and a source= inside a code fence are not citations", () => {
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir);
  const path = join(p.dir, chapter.draft);
  writeFileSync(path, readFileSync(path, "utf8") + [
    "", "@diagram dataflow id=events source=events.dataflow.json", "",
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

// ---------------------------------------------------------------- scope and phase rules

const admission = { slug: "graph-admission", topic: "How a workflow graph is admitted", panels: 5 };

test("plan leaves out phases not requested, and gives each requested phase its own chapters", () => {
  const only3 = plan({ ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [3] });
  assert.equal(only3.status, 0, only3.stderr);
  // EvidencePort is a Phase 2 neighbour of runGraph().
  assert.deepEqual(allNodes(readJson(only3.out)), [
    "lab12_interpreter_rungraph", "lab12_readme_adr_0001", "lab12_walker_walktrace",
    "lab12_workflow_graph_admitworkflowgraph", "lessons_0017_lesson", "lessons_0018_lesson"]);

  const both = plan({ ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [3, 2] });
  assert.equal(both.status, 0, both.stderr);
  const doc = readJson(both.out);
  assert.deepEqual(doc.chapters.map((c) => c.phase), [2, 3]);
  assert.deepEqual(doc.chapters[0].panels.flatMap((p) => p.nodes), ["lab11_evidence_port"]);
  for (const c of doc.chapters)
    for (const s of c.panels.flatMap((p) => p.sources))
      assert.ok(c.phase === 2 ? /11-evidence|0016/.test(s) : !/11-evidence|0016/.test(s), `${s} in phase ${c.phase}`);
});

test("plan refuses seeds that resolve only to unshipped or out-of-scope nodes", () => {
  // OpenAICompatGateway is lab 17, whose lesson 0028 is not shipped.
  const r = plan({ ...admission, seeds: ["OpenAICompatGateway"], phases: [5] });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /SEED-none/);
});

test("a lesson range keeps only nodes from lessons inside it and their labs", () => {
  const p = plan({ ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [2, 3], lessons: ["0017", "0018"] });
  assert.equal(p.status, 0, p.stderr);
  const doc = readJson(p.out);
  assert.ok(!allNodes(doc).includes("lab11_evidence_port"));
  assert.equal(allNodes(doc).length, 6);
  assert.deepEqual(Object.keys(doc.scope.lessons), ["0017", "0018"]);
});

test("plan refuses a panel count outside 5 to 30", () => {
  for (const panels of [4, 31, 7.5]) {
    const r = plan({ ...admission, seeds: ["admitWorkflowGraph"], phases: [3], panels });
    assert.equal(r.status, 1, `panels ${panels}`);
    assert.match(r.stderr, /PANELS-range/);
  }
});

test("plan refuses a panel count too small to give each chapter a panel", () => {
  // Six phases, one shipped lesson each, all linked to the first.
  const phases = [1, 2, 3, 4, 5, 6];
  const roadmap = "# Roadmap\n" + phases.map((n) =>
    `\n## Phase ${n} — p${n}\n\n| # | Lesson | Lab | Win | Status |\n|---|---|---|---|---|\n| 000${n} | L${n} | — | w | ✅ |\n`).join("");
  const nodes = phases.map((n) => ({ id: `l${n}`, label: `L${n}`, norm_label: `l${n}`, community: n, source_file: `lessons/000${n}-l.html` }));
  const graph = { built_at_commit: "", nodes, links: phases.slice(1).map((n) => ({ source: "l1", target: `l${n}`, relation: "references", confidence: "EXTRACTED" })) };
  const r = plan({ ...admission, seeds: ["l1"], phases, panels: 5 }, { graph, roadmap });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /PANELS-too-few/);
});

test("the same request and graph give a byte-identical plan", () => {
  const req = { ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [2, 3] };
  const a = plan(req);
  const b = plan(req);
  assert.equal(readFileSync(a.out, "utf8"), readFileSync(b.out, "utf8"));
});

test("panel ids survive a graph change that does not touch the panel's nodes", async (t) => {
  const req = { ...admission, seeds: ["admitWorkflowGraph", "lab12_interpreter_rungraph"], phases: [3] };
  const link = (id) => ["lab12_interpreter_rungraph", id];
  const z1 = labNode("lab12_z1", "resume.ts", 6);
  const ids = (graph) =>
    new Map(readJson(plan(req, { graph }).out).chapters.flatMap((c) => c.panels).map((p) => [p.id, p.nodes]));
  const before = ids(graphWith([z1], [link("lab12_z1")]));
  assert.ok(before.size >= 5);
  const changes = {
    // A new file in runGraph's community that sorts before every other source.
    "one node in a new file": [labNode("lab12_z2", "checkpoint-store.ts", 6)],
    // The review's case: one community grows until it would take a panel from the other.
    "two nodes in one community": [labNode("lab12_z2", "aaa.ts", 6), labNode("lab12_z3", "aab.ts", 6)],
  };
  for (const [name, added] of Object.entries(changes)) {
    await t.test(name, () => {
      const after = ids(graphWith([z1, ...added], [link("lab12_z1"), ...added.map((n) => link(n.id))]));
      for (const [id, nodes] of before) assert.deepEqual(after.get(id), nodes, `panel ${id} changed`);
    });
  }
});

test("plan records the current commit and warns when the graph was built at another", () => {
  const stale = plan("request-admission.json");
  assert.equal(stale.status, 0);
  assert.match(stale.stderr, /GRAPH-stale/);
  assert.equal(readJson(stale.out).graph.currentCommit, REV);

  const fresh = plan("request-admission.json", { graph: graphWith([], [], { built_at_commit: REV }) });
  assert.equal(fresh.status, 0);
  assert.doesNotMatch(fresh.stderr, /GRAPH-stale/);
});

test("a chapter that needs more than four diagrams is split, and stays in its phase", () => {
  // The seed links to five pairs; each pair is one community with an edge inside it.
  const pairs = [1, 2, 3, 4, 5].flatMap((c) => [labNode(`a${c}`, `a${c}.ts`, 100 + c), labNode(`b${c}`, `b${c}.ts`, 100 + c)]);
  const links = [1, 2, 3, 4, 5].flatMap((c) => [[`a${c}`, `b${c}`], ["lab12_walker_walktrace", `a${c}`], ["lab12_walker_walktrace", `b${c}`]]);
  const req = { ...admission, seeds: ["lab12_walker_walktrace"], phases: [3], panels: 6 };
  const p = plan(req, { graph: graphWith(pairs, links) });
  assert.equal(p.status, 0, p.stderr);
  const doc = readJson(p.out);
  assert.equal(doc.grouping, "community");
  assert.ok(doc.chapters.length >= 2, `${doc.chapters.length} chapter(s)`);
  for (const c of doc.chapters) {
    assert.equal(c.phase, 3);
    assert.ok(c.panels.filter((x) => x.diagram).length <= 4, `${c.id} needs more than four diagrams`);
  }
  assert.deepEqual(doc.chapters.slice(0, 2).map((c) => c.id), ["graph-admission-phase-3", "graph-admission-phase-3-2"]);
  // Panel ids come from the phase, not the part, so a split never renumbers a panel.
  for (const panel of doc.chapters[1].panels) assert.match(panel.id, /^graph-admission-phase-3-[0-9a-f]{8}$/);
});

test("a split spreads diagrams evenly over the fewest chapters, so no chapter is left with one panel", () => {
  // Nine pairs, each one community with an edge inside it: filled four at a time they leave 4 + 4 + 1.
  const ids = [1, 2, 3, 4, 5, 6, 7, 8, 9];
  const pairs = ids.flatMap((c) => [labNode(`a${c}`, `a${c}.ts`, 100 + c), labNode(`b${c}`, `b${c}.ts`, 100 + c)]);
  const links = ids.flatMap((c) => [[`a${c}`, `b${c}`], ["lab12_walker_walktrace", `a${c}`], ["lab12_walker_walktrace", `b${c}`]]);
  const req = { ...admission, seeds: ["lab12_walker_walktrace"], phases: [3], panels: 10 };
  const p = plan(req, { graph: graphWith(pairs, links) });
  assert.equal(p.status, 0, p.stderr);
  const doc = readJson(p.out);
  const diagrams = doc.chapters.map((c) => c.panels.filter((x) => x.diagram).length);
  const total = diagrams.reduce((a, b) => a + b, 0);
  assert.equal(doc.chapters.length, Math.ceil(total / 4), `diagrams per chapter: ${diagrams.join("/")}`);
  assert.ok(Math.max(...diagrams) - Math.min(...diagrams) <= 1, `diagrams per chapter: ${diagrams.join("/")}`);
});

function checkFindings(p) {
  const { status, report } = check(p);
  return { status, rules: report.findings.map((f) => f.rule) };
}

test("check refuses a chapter that cites a source from another phase", () => {
  const p = plan({ ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [2, 3] });
  const doc = readJson(p.out);
  const chapter = doc.chapters.find((c) => c.phase === 3);
  const other = "lessons/0016-evidence-enters-the-loop.html";
  writeDraft(doc, p.dir, (panel, i) => (i === 0 ? [other] : panel.sources), { chapter, extra: [other] });
  writeDraft(doc, p.dir, undefined, { chapter: doc.chapters.find((c) => c.phase === 2) });
  const { status, rules } = checkFindings(p);
  assert.equal(status, 1);
  assert.ok(rules.includes("SCOPE-phase"), rules.join(", "));
  assert.ok(!rules.includes("SCOPE-source"), rules.join(", "));
});

test("check refuses a source line range that does not exist at the pinned revision", () => {
  const p = plan("request-admission.json");
  writeDraft(readJson(p.out), p.dir, undefined, { lines: "15:40" });
  const { status, rules } = checkFindings(p);
  assert.equal(status, 1);
  assert.ok(rules.length > 0 && rules.every((r) => r === "SOURCE-lines"), rules.join(", "));
});

test("check refuses a draft whose revision does not resolve", () => {
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir);
  const path = join(p.dir, chapter.draft);
  writeFileSync(path, readFileSync(path, "utf8").replace(REV, "3".repeat(40)));
  const { status, rules } = checkFindings(p);
  assert.equal(status, 1);
  assert.deepEqual([...new Set(rules)], ["SOURCE-revision"]);
});

test("check refuses a draft whose panel count differs from the plan", () => {
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir);
  const path = join(p.dir, chapter.draft);
  const gone = chapter.panels.at(-1);
  const src = readFileSync(path, "utf8");
  writeFileSync(path, cutAtPanel(src, gone.id));
  const { status, rules } = checkFindings(p);
  assert.equal(status, 1);
  assert.ok(rules.includes("PANEL-count"), rules.join(", "));
});

test("hub shows a marker where the summary crosses into the next phase", () => {
  const p = plan({ ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [2, 3] });
  const doc = readJson(p.out);
  for (const chapter of doc.chapters) {
    writeDraft(doc, p.dir, undefined, { chapter });
    finalise(chapter, p.dir);
  }
  const h = hub(p);
  assert.equal(h.status, 0, h.stderr);
  const page = readFileSync(join(h.out, "index.html"), "utf8");
  const markers = [...page.matchAll(/class="phase-marker"[^>]*>([^<]*)</g)].map((m) => m[1]);
  assert.deepEqual(markers, ["Phase 2", "Phase 3"]);
  const manifest = readJson(join(h.out, "manifest.json"));
  assert.deepEqual(manifest.chapters.map((c) => c.phase), [2, 3]);
  assert.deepEqual(manifest.lessonsCovered, ["0016", "0017", "0018"]);
});

test("an ADR that an in-scope lesson cites in its text is an allowed source of that lesson's panel", () => {
  const p = plan({ ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [3] });
  assert.equal(p.status, 0, p.stderr);
  const panel = readJson(p.out).chapters.flatMap((c) => c.panels).find((x) => x.nodes.includes("lessons_0018_lesson"));
  assert.ok(panel.sources.includes(ADR), panel.sources.join(", "));
});

test("a draft missing one panel gets one named failure, not two", () => {
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir);
  const path = join(p.dir, chapter.draft);
  const gone = chapter.panels.at(-1);
  const src = readFileSync(path, "utf8");
  writeFileSync(path, cutAtPanel(src, gone.id));
  assert.deepEqual(checkFindings(p).rules, ["PANEL-count"]);
});

test("the panel count is a target: plan picks the grouping closest to it", () => {
  const req = { ...admission, seeds: ["admitWorkflowGraph", "lab12_interpreter_rungraph"], phases: [3] };
  const total = (doc) => doc.chapters.reduce((k, c) => k + c.panels.length, 0);
  // Six nodes in six source files of two communities: 6 by node, 6 by file, 2 by community.
  // The tie at 6 goes to the finer grouping.
  const six = readJson(plan({ ...req, panels: 6 }).out);
  assert.equal(six.grouping, "node");
  assert.equal(total(six), 6);
  const r = plan({ ...req, panels: 5, seeds: ["walkTrace"] });
  assert.match(r.stderr, /PANELS-range/);
});

// ---------------------------------------------------------------- the term gate

/** Plan the admission request, write its draft with `options`, and check it. */
function checkDraft(options) {
  const p = plan("request-admission.json");
  writeDraft(readJson(p.out), p.dir, undefined, options);
  return { ...check(p), p };
}
const firstPanelSays = (text) => ({ body: (_, i) => (i === 0 ? text : "This part shows one step.") });

test("check refuses an unregistered Technical Name, naming the term and the panel", () => {
  const { status, report, p } = checkDraft(firstPanelSays("The **gate token** refuses a move."));
  assert.equal(status, 1);
  assert.deepEqual(report.findings.map((f) => [f.rule, f.panel]), [["TERM-1", firstPanelId(p)]]);
  assert.match(report.findings[0].msg, /gate token/);
});

test("check refuses a code identifier written as plain prose", () => {
  const { status, report } = checkDraft(firstPanelSays("The admitWorkflowGraph() call refuses a bad file."));
  assert.equal(status, 1);
  assert.deepEqual(report.findings.map((f) => f.rule), ["TERM-1"]);
  assert.match(report.findings[0].msg, /admitWorkflowGraph\(\)/);
});

test("check passes registered names, aliases, ordinary words and code identifiers", () => {
  const { status, report } = checkDraft(firstPanelSays(
    "The **workflow graph** is data. A WorkflowGraph file passes `admitWorkflowGraph()` before any job runs. " +
    "Each guard names one check in TypeScript."));
  assert.deepEqual(report.findings, []);
  assert.equal(status, 0);
});

test("check reports banned words and coinages with the linter's rule ids", async (t) => {
  for (const [text, rule] of [["We delve into each move.", "BAN-words"], ["The loop keeps an honest ledger.", "TERM-2"]]) {
    await t.test(rule, () => {
      const { status, report } = checkDraft(firstPanelSays(text));
      assert.equal(status, 1);
      assert.deepEqual(report.findings.map((f) => f.rule), [rule]);
    });
  }
});

const statusTable = ["", "| Capability | Status |", "|---|---|", "| Checkpoint resume | implemented in lab 12 |", "| Live runs | planned |"];

test("status labels pass in one closing table and fail anywhere else", async (t) => {
  await t.test("one table in the last panel passes", () => {
    const { status, report } = checkDraft({ tail: statusTable });
    assert.deepEqual(report.findings, []);
    assert.equal(status, 0);
  });
  await t.test("a label in prose fails", () => {
    const { status, report, p } = checkDraft({ ...firstPanelSays("Checkpoint resume is implemented in lab 12."), tail: statusTable });
    assert.equal(status, 1);
    assert.deepEqual(report.findings.map((f) => [f.rule, f.panel]), [["PARA-6", firstPanelId(p)]]);
  });
  await t.test("a second table fails", () => {
    const { report } = checkDraft({ ...firstPanelSays(statusTable.slice(1).join("\n")), tail: statusTable });
    assert.ok(report.findings.length > 0);
    assert.ok(report.findings.every((f) => f.rule === "PARA-6"), report.findings.map((f) => f.rule).join(", "));
  });
});

test("check never writes to the term registry", () => {
  const terms = join(REPO, "wiki", "terms");
  const snapshot = () => readdirSync(terms).map((f) => [f, readFileSync(join(terms, f), "utf8")]);
  const before = snapshot();
  checkDraft(firstPanelSays("The **gate token** refuses a move."));
  assert.deepEqual(snapshot(), before);
});

test("the plan proposes panel titles that pass the term gate", () => {
  // Node labels such as admitWorkflowGraph() would fail as bare headings.
  const { status, report } = checkDraft({});
  assert.deepEqual(report.findings, []);
  assert.equal(status, 0);
});

test("the term gate reads code spans, plurals and code-shaped aliases correctly", async (t) => {
  const cases = [
    ["bold inside a code span is code", "Run `a **b** c` before a move.", []],
    ["a registered term in the plural passes", "Two **guards** check each move.", []],
    ["a code-shaped alias matches its exact spelling only", "The workflowGraph value is data.", ["TERM-1"]],
  ];
  for (const [name, text, rules] of cases) {
    await t.test(name, () => {
      assert.deepEqual(checkDraft(firstPanelSays(text)).report.findings.map((f) => f.rule), rules);
    });
  }
});

test("Hermes OS status labels are status labels too", () => {
  const { report } = checkDraft(firstPanelSays("The design is scaffolded and the rest is an open decision."));
  assert.deepEqual(report.findings.map((f) => f.rule), ["PARA-6"]);
});

// ---------------------------------------------------------------- staleness

/** Build one finished summary under `<root>/<slug>/` and return the root. */
function finishedSummary(request = "request-admission.json", { graph = GRAPH } = {}) {
  const p = plan(request, { graph });
  const doc = readJson(p.out);
  for (const chapter of doc.chapters) {
    writeDraft(doc, p.dir, undefined, { chapter });
    finalise(chapter, p.dir);
  }
  const root = join(p.dir, "summaries");
  const r = run("hub", p.out, p.dir, "--repo", REPO, "--out", join(root, doc.slug));
  assert.equal(r.status, 0, r.stderr);
  return root;
}

function stale(root, { roadmap = ROADMAP, graph = GRAPH, repo = REPO } = {}) {
  const dir = scratch();
  if (roadmap.startsWith("#")) {
    const path = join(dir, "ROADMAP.md");
    writeFileSync(path, roadmap);
    roadmap = path;
  }
  if (typeof graph === "object") {
    const path = join(dir, "graph.json");
    writeFileSync(path, JSON.stringify(graph));
    graph = path;
  }
  const r = run("stale", "--summaries", root, "--roadmap", roadmap, "--graph", graph, "--repo", repo, "--json");
  return { status: r.status, stderr: r.stderr, report: r.stdout ? JSON.parse(r.stdout) : null };
}

const SHIPPED_0019 = "| 0019 | Interruption | `12-workflow-graph` continues | parks | ✅ |";
const roadmapWith = (row) => readFileSync(ROADMAP, "utf8").replace(/(\| 0018 \|.*\n)/, `$1${row}\n`);

test("stale lists a summary whose phase gained a shipped lesson", () => {
  const root = finishedSummary();
  assert.deepEqual(stale(root).report.stale, []);
  const r = stale(root, { roadmap: roadmapWith(SHIPPED_0019) });
  assert.equal(r.status, 0);
  assert.deepEqual(r.report.stale.map((s) => [s.slug, s.lessons]), [["graph-admission", ["0019"]]]);
});

test("a lesson shipped in another phase, or not yet shipped, leaves the summary fresh", () => {
  const root = finishedSummary();
  const phase5 = readFileSync(ROADMAP, "utf8").replace("| a local gateway | ▶ |", "| a local gateway | ✅ |");
  assert.deepEqual(stale(root, { roadmap: phase5 }).report.stale, []);
  assert.deepEqual(stale(root, { roadmap: roadmapWith(SHIPPED_0019.replace("✅", "○")) }).report.stale, []);
});

test("a lesson outside the summary's lesson range leaves it fresh", () => {
  const root = finishedSummary({ ...admission, seeds: ["admitWorkflowGraph", "lab12_interpreter_rungraph"], phases: [3], lessons: ["0017", "0018"] });
  assert.deepEqual(stale(root, { roadmap: roadmapWith(SHIPPED_0019) }).report.stale, []);
});

test("a graph rebuilt at another commit marks the summary stale", () => {
  const root = finishedSummary();
  const r = stale(root, { graph: graphWith([], [], { built_at_commit: "4".repeat(40) }) });
  assert.deepEqual(r.report.stale.map((s) => [s.slug, s.graph]),
    [["graph-admission", { summary: "1".repeat(40), latest: "4".repeat(40) }]]);
});

test("with no summaries, stale reports nothing and exits zero", () => {
  const r = stale(join(scratch(), "summaries"));
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(r.report, { stale: [], findings: [], checked: 0 });
});

test("stale writes no files", () => {
  const root = finishedSummary();
  const snapshot = (dir) => readdirSync(dir, { recursive: true }).sort().map((f) => {
    const path = join(dir, f);
    return [f, statSync(path).isFile() ? readFileSync(path, "utf8") : "dir"];
  });
  const before = snapshot(dirname(root));
  stale(root, { roadmap: roadmapWith(SHIPPED_0019) });
  assert.deepEqual(snapshot(dirname(root)), before);
});

test("stale prints one line per stale summary without --json", () => {
  const root = finishedSummary();
  const roadmap = join(scratch(), "ROADMAP.md");
  writeFileSync(roadmap, roadmapWith(SHIPPED_0019));
  const r = run("stale", "--summaries", root, "--roadmap", roadmap, "--graph", GRAPH);
  assert.equal(r.status, 0);
  assert.match(r.stdout, /^STALE graph-admission: .*0019/m);
});

test("only a summary whose graph commit is older than the latest build is stale", () => {
  // A repository with two commits, older then newer.
  const repo = scratch();
  git(repo, "init", "-q");
  git(repo, "commit", "-q", "--allow-empty", "-m", "older");
  const older = git(repo, "rev-parse", "HEAD").trim();
  git(repo, "commit", "-q", "--allow-empty", "-m", "newer");
  const newer = git(repo, "rev-parse", "HEAD").trim();
  const at = (commit) => graphWith([], [], { built_at_commit: commit });

  const fromOlder = finishedSummary(undefined, { graph: at(older) });
  assert.deepEqual(stale(fromOlder, { graph: at(newer), repo }).report.stale.map((x) => x.graph),
    [{ summary: older, latest: newer }]);
  const fromNewer = finishedSummary(undefined, { graph: at(newer) });
  assert.deepEqual(stale(fromNewer, { graph: at(older), repo }).report.stale, []);
});

test("a broken manifest is a named finding and the other summaries are still listed", () => {
  const root = finishedSummary();
  for (const [name, bytes] of [["corrupt", "{not json"], ["partial", '{"slug":"partial"}']]) {
    mkdirSync(join(root, name));
    writeFileSync(join(root, name, "manifest.json"), bytes);
  }
  const r = stale(root, { roadmap: roadmapWith(SHIPPED_0019) });
  assert.equal(r.status, 1);
  assert.deepEqual(r.report.stale.map((x) => x.slug), ["graph-admission"]);
  assert.deepEqual(r.report.findings.map((f) => [f.rule, f.manifest.split("/").at(-2)]),
    [["MANIFEST-unreadable", "corrupt"], ["MANIFEST-unreadable", "partial"]]);
});

test("a graph with no commit is named, not silently skipped", () => {
  const root = finishedSummary();
  const r = stale(root, { graph: join(scratch(), "missing.json") });
  assert.equal(r.status, 0);
  assert.match(r.stderr, /GRAPH-unknown/);
});

test("with no summaries, a missing roadmap is never read", () => {
  const r = stale(join(scratch(), "summaries"), { roadmap: join(scratch(), "missing.md") });
  assert.equal(r.status, 0, r.stderr);
});

// ---------------------------------------------------------------- glossary, navigator, traversal

/** The one line of the hub page that holds the element with this id. */
function lineWithId(page, id) {
  const lines = page.split("\n").filter((l) => l.includes(`id="${id}"`));
  assert.equal(lines.length, 1, `expected one line with id="${id}", found ${lines.length}`);
  return lines[0];
}
/** The href of every link of one class on a line, in order. */
const linksOf = (line, cls) => [...line.matchAll(new RegExp(`<a class="${cls}" href="([^"]*)"`, "g"))].map((m) => m[1]);

/** A finished summary whose panels say what `body` gives them. */
function explorableHub(body = () => "This part shows one step.", request = "request-admission.json") {
  const p = plan(request);
  const doc = readJson(p.out);
  for (const chapter of doc.chapters) {
    writeDraft(doc, p.dir, undefined, { chapter, body });
    finalise(chapter, p.dir);
  }
  const h = hub(p);
  assert.equal(h.status, 0, h.stderr);
  return {
    doc,
    out: h.out,
    page: readFileSync(join(h.out, "index.html"), "utf8"),
    manifest: readJson(join(h.out, "manifest.json")),
    panels: doc.chapters.flatMap((c) => c.panels.map((panel) => ({ ...panel, href: `../${c.id}.html#${panel.id}` }))),
  };
}

const termBodies = (panel, i) => [
  "The workflow graph has a guard on each edge.",
  "A guard reads the WorkflowGraph.",
  "This part shows one step.",
  "Every port has workflow graphs behind it.",
  "This part shows one step.",
][i];

test("the hub glossary lists each term the drafts use once, with its definition, lesson and panels", () => {
  const { page, panels, out } = explorableHub(termBodies);
  const glossary = page.slice(page.indexOf('id="glossary"'));
  for (const slug of ["workflow-graph", "guard", "port", "langgraph-js"])
    assert.equal(glossary.split(`id="term-${slug}"`).length, 2, `${slug} appears once`);
  assert.doesNotMatch(page, /id="term-fake"/, "a registered term no draft uses is not listed");

  const guard = lineWithId(page, "term-guard");
  assert.match(guard, /A named check that decides whether an edge of the workflow graph may be taken\./);
  assert.match(guard, /0017/);
  assert.deepEqual(linksOf(guard, "lesson"), [relative(out, join(REPO, "lessons/0017-thinking-in-state-graphs.html"))]);
  assert.deepEqual(linksOf(guard, "panel"), [panels[0].href, panels[1].href]);
  // A plural and a code-shaped alias count as uses of the term.
  assert.deepEqual(linksOf(lineWithId(page, "term-workflow-graph"), "panel"), [panels[0].href, panels[1].href, panels[3].href]);
  // A heading counts too: the second panel is titled "ADR 0001 — Skip LangGraph.js, keep the port".
  assert.deepEqual(linksOf(lineWithId(page, "term-port"), "panel"), [panels[1].href, panels[3].href]);
  assert.deepEqual(linksOf(lineWithId(page, "term-langgraph-js"), "panel"), [panels[1].href]);
});

test("the navigator shows every planned node and links it to each panel that covers it", () => {
  const { page, panels, doc } = explorableHub();
  const svg = page.slice(page.indexOf("<svg"), page.indexOf("</svg>"));
  for (const node of allNodes(doc)) {
    assert.ok(svg.includes(`href="#node-${node}"`), `the drawing links ${node}`);
    // A node's entry links straight to the text of each panel covering it.
    const covering = panels.filter((panel) => panel.nodes.includes(node)).map((panel) => panel.href);
    assert.deepEqual(linksOf(lineWithId(page, `node-${node}`), "panel"), covering);
  }
  for (const panel of panels) {
    const line = lineWithId(page, `panel-${panel.id}`);
    assert.deepEqual(linksOf(line, "node"), panel.nodes.map((n) => `#node-${n}`));
    assert.deepEqual(linksOf(line, "chapter"), [panel.href]);
  }
});

test("panels link to their neighbours in reading order; the first and last have one each", () => {
  const request = { ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [2, 3] };
  const { page, panels, doc } = explorableHub(undefined, request);
  assert.ok(doc.chapters.length > 1, "the order crosses a chapter");
  panels.forEach((panel, i) => {
    const line = lineWithId(page, `panel-${panel.id}`);
    assert.deepEqual(linksOf(line, "prev"), i ? [`#panel-${panels[i - 1].id}`] : []);
    assert.deepEqual(linksOf(line, "next"), i < panels.length - 1 ? [`#panel-${panels[i + 1].id}`] : []);
  });
});

test("related-panel links follow extracted edges only", () => {
  const { page, panels } = explorableHub();
  const of = (node) => panels.find((panel) => panel.nodes.includes(node));
  const related = (node) => linksOf(lineWithId(page, `panel-${of(node).id}`), "related").sort();
  // walkTrace() calls admitWorkflowGraph(); its edge to runGraph() is inferred, so it links nowhere.
  assert.deepEqual(related("lab12_walker_walktrace"), [`#panel-${of("lab12_workflow_graph_admitworkflowgraph").id}`]);
  assert.deepEqual(
    related("lab12_workflow_graph_admitworkflowgraph"),
    ["lab12_interpreter_rungraph", "lab12_readme_adr_0001", "lab12_walker_walktrace", "lessons_0017_lesson"]
      .map((n) => `#panel-${of(n).id}`).sort()
  );
});

test("the plan records related panels from extracted edges", () => {
  const doc = readJson(plan("request-admission.json").out);
  const panels = doc.chapters.flatMap((c) => c.panels);
  const of = (node) => panels.find((panel) => panel.nodes.includes(node)).id;
  const walker = panels.find((panel) => panel.id === of("lab12_walker_walktrace"));
  assert.deepEqual(walker.related, [of("lab12_workflow_graph_admitworkflowgraph")]);
});

test("the manifest records the glossary, node and traversal links the hub shows", () => {
  const { page, manifest } = explorableHub(termBodies);
  const hrefOf = new Map(manifest.chapters.flatMap((c) => c.panels.map((p) => [p.id, `${c.file}#${p.id}`])));
  assert.deepEqual(manifest.glossary.map((g) => g.slug), ["guard", "langgraph-js", "port", "workflow-graph"]);
  for (const entry of manifest.glossary) {
    assert.deepEqual(linksOf(lineWithId(page, `term-${entry.slug}`), "panel"), entry.panels.map((id) => hrefOf.get(id)));
    const shown = entry.definition.replace(/`([^`]+)`/g, "<code>$1</code>");
    assert.ok(lineWithId(page, `term-${entry.slug}`).includes(shown), `${entry.slug} definition`);
  }
  for (const node of manifest.navigator.nodes)
    assert.deepEqual(linksOf(lineWithId(page, `node-${node.id}`), "panel"), node.panels.map((id) => hrefOf.get(id)));
  for (const panel of manifest.chapters.flatMap((c) => c.panels)) {
    const line = lineWithId(page, `panel-${panel.id}`);
    assert.deepEqual(linksOf(line, "prev"), panel.prev ? [`#panel-${panel.prev}`] : []);
    assert.deepEqual(linksOf(line, "next"), panel.next ? [`#panel-${panel.next}`] : []);
    assert.deepEqual(linksOf(line, "related"), panel.related.map((id) => `#panel-${id}`));
    for (const slug of panel.terms) assert.ok(manifest.glossary.find((g) => g.slug === slug).panels.includes(panel.id));
  }
  // The navigator draws extracted edges only: the inferred walkTrace()-runGraph() edge is absent.
  const pair = ["lab12_interpreter_rungraph", "lab12_walker_walktrace"].join();
  assert.ok(!manifest.navigator.edges.some((e) => [...e].sort().join() === pair));
  // The fixture's four extracted edges among the five planned nodes: three into admitWorkflowGraph(), plus runGraph()'s.
  assert.equal(manifest.navigator.edges.length, 4);
});

test("a glossary definition is the note's first sentence, with code spans shown as code", () => {
  const { page, manifest } = explorableHub(termBodies);
  // The fixture note has two sentences; only the first is the definition.
  assert.equal(manifest.glossary.find((g) => g.slug === "langgraph-js").definition, "A library that runs a graph of steps.");
  assert.match(lineWithId(page, "term-workflow-graph"), /admitted by <code>admitWorkflowGraph\(\)<\/code>\./);
});

test("the hub opens offline and has light and dark themes", () => {
  const { page } = explorableHub(termBodies);
  assert.doesNotMatch(page, /(?:src|href)="(?:[a-z]+:)?\/\//i, "no remote link or resource");
  assert.doesNotMatch(page, /<script[^>]*\bsrc=|<link[^>]*stylesheet|@import|url\(/i, "no external script or style");
  assert.match(page, /color-scheme: light dark/);
  assert.match(page, /@media \(prefers-color-scheme: dark\)/);
});

// ---------------------------------------------------------------- static diagram exports

const withDiagram = (panel, i) =>
  i === 0 ? 'This part shows one step.\n\n@sequence id=admit-flow title="Admission"\n| actor a | Author | frontend |\n| actor b | Parser | backend |\n| a | b | graph |' : "This part shows one step.";

/** Stand in for the skill's export step: light and dark SVG files beside the chapter. */
function exportDiagram(chapter, dir, id) {
  mkdirSync(join(dir, `${chapter.id}.diagrams`), { recursive: true });
  for (const theme of ["light", "dark"]) writeFileSync(join(dir, `${chapter.id}.diagrams`, `${id}-${theme}.svg`), "<svg/>");
}

test("hub refuses a chapter diagram with no static export, and writes nothing", async () => {
  const { existsSync } = await import("node:fs");
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir, undefined, { body: withDiagram });
  finalise(chapter, p.dir);
  const h = hub(p);
  assert.equal(h.status, 1);
  assert.match(h.stderr, /EXPORT-missing .*admit-flow/);
  assert.equal(existsSync(h.out), false);
});

test("the manifest lists each chapter diagram's light and dark exports", () => {
  const p = plan("request-admission.json");
  const chapter = writeDraft(readJson(p.out), p.dir, undefined, { body: withDiagram });
  finalise(chapter, p.dir);
  exportDiagram(chapter, p.dir, "admit-flow");
  const h = hub(p);
  assert.equal(h.status, 0, h.stderr);
  const [mc] = readJson(join(h.out, "manifest.json")).chapters;
  assert.deepEqual(mc.diagrams, [{
    id: "admit-flow",
    panel: chapter.panels[0].id,
    light: `../${chapter.id}.diagrams/admit-flow-light.svg`,
    dark: `../${chapter.id}.diagrams/admit-flow-dark.svg`,
  }]);
});

test("a status word inside a code span is an identifier, not a status label", () => {
  const { status, report } = checkDraft(firstPanelSays("The field `planned` holds the steps not taken yet."));
  assert.deepEqual(report.findings, []);
  assert.equal(status, 0);
});

test("check refuses a chapter diagram with no id, since its exports are named by it", () => {
  const noId = (panel, i) => (i === 0 ? withDiagram(panel, i).replace(" id=admit-flow", "") : "This part shows one step.");
  const { status, report } = checkDraft({ body: noId });
  assert.equal(status, 1);
  assert.deepEqual(report.findings.map((f) => f.rule), ["DIAGRAM-id"]);
});

test("check refuses a chapter with more than four diagrams", () => {
  const many = (panel, i) => withDiagram(panel, 0).replace("admit-flow", `flow-${i}`);
  const { status, report } = checkDraft({ body: many });
  assert.equal(status, 1);
  assert.deepEqual(report.findings.map((f) => f.rule), ["DIAGRAM-count"]);
});

test("check refuses chapters pinned to different revisions", () => {
  const p = plan({ ...admission, seeds: ["lab12_interpreter_rungraph", "admitWorkflowGraph"], phases: [2, 3] });
  const doc = readJson(p.out);
  writeDraft(doc, p.dir, undefined, { chapter: doc.chapters[0] });
  writeDraft(doc, p.dir, undefined, { chapter: doc.chapters[1] });
  // A second real commit with the same files, made without moving HEAD, which other tests read.
  const second = git(REPO, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "second").trim();
  const path = join(p.dir, doc.chapters[1].draft);
  writeFileSync(path, readFileSync(path, "utf8").replace(`repo_revision=${REV}`, `repo_revision=${second}`));
  const { status, report } = check(p);
  assert.equal(status, 1);
  assert.deepEqual(report.findings.map((f) => [f.rule, f.chapter]), [["REVISION-mixed", doc.chapters[1].id]]);
});

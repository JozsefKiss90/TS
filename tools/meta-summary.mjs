#!/usr/bin/env node
// meta-summary — plans, checks and assembles a meta-lesson summary.
//
//   node tools/meta-summary.mjs plan  <request.json> [--graph <g.json>] [--roadmap <r.md>] [--repo <dir>] --out <plan.json>
//   node tools/meta-summary.mjs check <plan.json> <chapter-dir> [--repo <dir>] [--json]
//   node tools/meta-summary.mjs hub   <plan.json> <chapter-dir> [--repo <dir>] --out <dir>
//   node tools/meta-summary.mjs stale [--summaries <dir>] [--roadmap <r.md>] [--graph <g.json>] [--repo <dir>] [--json]
//
// --graph, --roadmap and --repo default to this repository's graphify-out/graph.json,
// ROADMAP.md and root. --repo is where ADR files, line ranges and HEAD are read.
// --summaries defaults to summaries/ at the repository root, one folder per slug.
//
// A summary collects what shipped lessons teach about one topic. The Graphify
// graph supplies its structure, and Archify renders each chapter. This tool
// holds every rule a summary must meet; the meta-summary skill holds only the
// procedure. Spec: .scratch/meta-lesson-summaries/spec.md
//
// Every finding names its rule id. Findings exit 1; usage errors exit 2.
// `stale` only lists: a stale summary is information and exits 0, while an
// unreadable manifest is a finding and exits 1.
// Tests: node --test tools/test/*.test.mjs
//
// Scope: a node is in scope when its source is a shipped (✅) lesson in a
// requested phase and lesson range, the lab such a lesson lists, or an ADR an
// in-scope node names. A lab belongs to the phase of the earliest shipped
// lesson that lists it, so no source belongs to two phases.
//
// The tool reads the graph and never writes it. No dependencies beyond Node 18+
// and a `git` binary, which reads HEAD and pinned line ranges in --repo.

import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { join, relative, resolve } from "node:path";
import { STATUS_LABEL, directiveArg, draftBlocks, escapeRe, lint, loadTermRegistry, termGate, termsUsed, withoutCode } from "./lib/prose-lint.mjs";

const ROOT = resolve(process.argv[1], "..", "..");

// ---------------------------------------------------------------- utilities

const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");
const readJson = (path) => JSON.parse(readFileSync(path, "utf8"));
// Byte order, not localeCompare: a plan must sort the same on every machine.
const byCode = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
/** A path with forward slashes, as links and manifests spell it on every platform. */
const slashed = (path) => path.split("\\").join("/");
const writeJson = (path, value) => writeFileSync(path, JSON.stringify(value, null, 2) + "\n");

function fail(message, code = 2) {
  console.error(`meta-summary: ${message}`);
  process.exit(code);
}

/** `--name value` from an argument list, or the fallback. */
function option(args, name, fallback) {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
}

// Options that take no value; every other `--option` consumes the next argument.
const FLAGS = new Set(["--json"]);

/** Positional arguments: everything that is not an option or its value. */
function positionals(args) {
  const out = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i].startsWith("--")) { if (!FLAGS.has(args[i])) i++; continue; }
    out.push(args[i]);
  }
  return out;
}

// ---------------------------------------------------------------- the graph

/**
 * The graph as the planner needs it: nodes by id, and the neighbours of each
 * node over EXTRACTED edges only. An INFERRED edge is structure from
 * proximity, so it never selects a node or links two panels.
 */
function loadGraph(path) {
  const bytes = readFileSync(path);
  const raw = JSON.parse(bytes.toString("utf8"));
  const nodes = new Map(raw.nodes.map((n) => [n.id, n]));
  const neighbours = new Map([...nodes.keys()].map((id) => [id, new Set()]));
  for (const link of raw.links || raw.edges || []) {
    if (link.confidence !== "EXTRACTED") continue;
    if (!nodes.has(link.source) || !nodes.has(link.target)) continue;
    neighbours.get(link.source).add(link.target);
    neighbours.get(link.target).add(link.source);
  }
  return { nodes, neighbours, builtAtCommit: raw.built_at_commit || "", sha256: sha256(bytes) };
}

// ---------------------------------------------------------------- scope

/** Lesson rows of the roadmap: id -> { phase, shipped, labs }. */
function loadRoadmap(path) {
  const lessons = new Map();
  let phase = null;
  for (const line of readFileSync(path, "utf8").split("\n")) {
    if (/^##\s/.test(line)) { phase = Number((/^##\s+Phase\s+(\d+)\b/.exec(line) || [])[1] ?? NaN); continue; }
    const row = /^\|\s*(\d{4}[a-z]?)\s*\|/.exec(line);
    if (!row || Number.isNaN(phase) || phase === null) continue;
    const cells = line.split("|").slice(1, -1).map((c) => c.trim());
    lessons.set(row[1], {
      phase,
      shipped: cells.at(-1).includes("✅"),
      labs: [...(cells[2] || "").matchAll(/`(\d{2}-[a-z0-9-]+)`/g)].map((m) => m[1]),
    });
  }
  return lessons;
}

/**
 * What a request may cover: in-scope lessons and labs, each with its phase,
 * plus the earliest in-scope lesson of each lab (for ordering).
 */
function scopeOf(roadmap, request) {
  const range = request.lessons || null;
  const rows = [...roadmap].sort(([a], [b]) => byCode(a, b)).filter(([, l]) => l.shipped);
  const labPhase = new Map();
  for (const [, l] of rows)
    for (const lab of l.labs) if (!labPhase.has(lab)) labPhase.set(lab, l.phase);
  const lessons = {};
  const labs = {};
  const firstLesson = new Map();
  for (const [id, l] of rows) {
    if (!request.phases.includes(l.phase)) continue;
    if (!inRange(id, range)) continue;
    lessons[id] = l.phase;
    for (const lab of l.labs) {
      if (!request.phases.includes(labPhase.get(lab))) continue;
      labs[lab] = labPhase.get(lab);
      if (!firstLesson.has(lab)) firstLesson.set(lab, id);
    }
  }
  const sortedLabs = Object.fromEntries(Object.entries(labs).sort(([a], [b]) => byCode(a, b)));
  // The range is kept so the staleness mode ignores lessons the request left out.
  return { scope: { lessons, labs: sortedLabs, range }, firstLesson };
}

/** True when lesson `id` lies inside an inclusive `[from, to]` range; a null range holds every lesson. */
const inRange = (id, range) => !range || (byCode(id, range[0]) >= 0 && byCode(id, range[1]) <= 0);

const lessonOf = (path) => (/^lessons\/(\d{4}[a-z]?)-/.exec(path) || [])[1];
const labOf = (path) => (/^hermes-sdk-lab\/(\d{2}-[a-z0-9-]+)\//.exec(path) || [])[1];

/** The phase a source path belongs to under a plan's scope, or undefined if out of scope. */
function phaseOfSource(scope, path) {
  const lesson = lessonOf(path);
  if (lesson) return scope.lessons[lesson];
  const lab = labOf(path);
  return lab ? scope.labs[lab] : undefined;
}

/**
 * The ADRs a node cites, as `docs/adr/NNNN-*.md` paths that exist in the repo:
 * those its label names (Graphify's docref nodes) and those its source file
 * names in its text (a lesson linking an ADR).
 */
function adrFinder(repo) {
  const dir = join(repo, "docs", "adr");
  const files = existsSync(dir) ? readdirSync(dir).filter((f) => f.endsWith(".md")).sort(byCode) : [];
  const named = (text) =>
    [...String(text).matchAll(/\bADR[\s-]?(\d{4})\b/gi)]
      .map((m) => files.find((f) => f.startsWith(`${m[1]}-`)))
      .filter(Boolean)
      .map((f) => `docs/adr/${f}`);
  const inFile = new Map();
  const fromFile = (path) => {
    if (!inFile.has(path)) {
      const full = join(repo, path);
      inFile.set(path, files.length && existsSync(full) ? named(readFileSync(full, "utf8")) : []);
    }
    return inFile.get(path);
  };
  return (node) => [...named(node.label), ...fromFile(node.source_file)];
}

/** Run git in `repo`; returns { status, stdout }. */
const git = (repo, ...args) => spawnSync("git", ["-C", repo, ...args], { encoding: "utf8", maxBuffer: 1 << 26 });

function currentCommit(repo) {
  const r = git(repo, "rev-parse", "HEAD");
  return r.status === 0 ? r.stdout.trim() : "";
}

// ---------------------------------------------------------------- plan

// Archify renders at most four native diagrams in one explainer.
const MAX_DIAGRAMS = 4;
const PANELS_MIN = 5;
const PANELS_MAX = 30;

/**
 * A seed is an exact node id, or a vocabulary token matched against node
 * labels as a whole word, case ignored ("walkTrace" finds "walkTrace()").
 */
function resolveSeeds(graph, seeds) {
  const found = new Set();
  for (const seed of seeds) {
    if (graph.nodes.has(seed)) { found.add(seed); continue; }
    const token = escapeRe(seed.toLowerCase());
    const word = new RegExp(`(^|[^a-z0-9_])${token}($|[^a-z0-9_])`);
    for (const [id, node] of graph.nodes) {
      if (word.test((node.norm_label || node.label || "").toLowerCase())) found.add(id);
    }
  }
  return found;
}

const bySourceThenId = (a, b) => byCode(a.source_file, b.source_file) || byCode(a.id, b.id);

/** How many of `ids` the node shares an extracted edge with. */
const linksInto = (graph, node, ids) => [...graph.neighbours.get(node.id)].filter((x) => ids.has(x)).length;

/**
 * The ways a phase's nodes can be cut into panels, finest first. A panel is
 * always a whole unit of the graph (a community, one community's nodes from
 * one source file, or one node), never a count-sized slice. So a panel's id depends
 * on its own nodes only: a change elsewhere in the graph cannot renumber it.
 */
const community = (n) => (Number.isInteger(n.community) ? n.community : -1);
const GROUPINGS = [
  { name: "node", key: (n) => [community(n), `${n.source_file}\u0000${n.id}`] },
  { name: "community-file", key: (n) => [community(n), n.source_file] },
  { name: "community", key: (n) => [community(n), ""] },
];

function unitsOf(nodes, grouping) {
  const units = new Map();
  for (const n of [...nodes].sort(bySourceThenId)) {
    const [c, file] = grouping.key(n);
    const k = `${String(c).padStart(12, "0")}\u0000${file}`;
    if (!units.has(k)) units.set(k, []);
    units.get(k).push(n);
  }
  return [...units].sort(([a], [b]) => byCode(a, b)).map(([, unit]) => unit);
}

/**
 * The grouping whose panel total is closest to the requested count, within
 * PANELS_MIN..PANELS_MAX; a tie goes to the finer one. The count is a target:
 * stable ids matter more than hitting it exactly.
 */
function chooseGrouping(phaseNodes, target) {
  const options = GROUPINGS.map((g) => ({ g, total: phaseNodes.reduce((k, nodes) => k + unitsOf(nodes, g).length, 0) }));
  const fits = options.filter((o) => o.total >= PANELS_MIN && o.total <= PANELS_MAX);
  if (!fits.length)
    fail(`PANELS-range: no grouping gives ${PANELS_MIN} to ${PANELS_MAX} panels (${options.map((o) => `${o.g.name} ${o.total}`).join(", ")}); narrow or widen the seeds or phases`, 1);
  return fits.reduce((best, o) => (Math.abs(o.total - target) < Math.abs(best.total - target) ? o : best)).g;
}

/** True when two of the group's nodes share an extracted edge: structure worth a diagram. */
const hasStructure = (graph, group) => {
  const ids = new Set(group.map((n) => n.id));
  return group.some((n) => linksInto(graph, n, ids) > 0);
};

/**
 * One phase's chapters. Panels are ordered by the earliest lesson they draw on;
 * a new chapter starts when the current one holds its even share of the diagram
 * panels, using the fewest chapters that keep each within MAX_DIAGRAMS.
 */
/** A node label as a heading that passes the term gate: code-shaped words go in backticks. */
function titleFor(label, gate) {
  let title = label;
  for (const t of gate(label))
    if (t.kind === "code") title = title.replace(new RegExp(`(?<![\\w\`])${escapeRe(t.term)}(?![\\w\`])`), "`$&`");
  return title;
}

function chaptersFor({ graph, slug, topic, phase, nodes, grouping, lessonKey, adrs, gate }) {
  const base = `${slug}-phase-${phase}`;
  const panels = unitsOf(nodes, grouping)
    .map((group) => {
      const ids = group.map((n) => n.id).sort(byCode);
      const inside = new Set(ids);
      const lead = [...group].sort((a, b) => linksInto(graph, b, inside) - linksInto(graph, a, inside) || byCode(a.id, b.id))[0];
      return {
        key: group.map((n) => lessonKey(n.source_file)).sort(byCode)[0],
        ids,
        title: titleFor(lead.label, gate),
        sources: [...new Set(group.flatMap((n) => [n.source_file, ...adrs(n)]))].sort(byCode),
        diagram: hasStructure(graph, group),
      };
    })
    .sort((a, b) => byCode(a.key, b.key) || byCode(a.ids[0], b.ids[0]));

  // Spread the diagram panels evenly over the fewest chapters that hold them:
  // filling four at a time can leave a last chapter of one panel (4 + 4 + 1).
  const needed = panels.filter((p) => p.diagram).length;
  const parts = Math.max(1, Math.ceil(needed / MAX_DIAGRAMS));
  const quota = (i) => Math.floor(needed / parts) + (i < needed % parts ? 1 : 0);
  const chapters = [];
  for (const panel of panels) {
    let chapter = chapters.at(-1);
    if (!chapter || (panel.diagram && chapter.panels.filter((p) => p.diagram).length >= quota(chapters.length - 1))) {
      const n = chapters.length + 1;
      const id = n === 1 ? base : `${base}-${n}`;
      chapter = { id, phase, title: n === 1 ? `Phase ${phase}: ${topic}` : `Phase ${phase}: ${topic} (part ${n})`, draft: `${id}.archify.md`, panels: [] };
      chapters.push(chapter);
    }
    chapter.panels.push({
      // Derived from the phase and the node ids, so neither a rebuild over
      // unchanged nodes nor a diagram split renumbers it.
      id: `${base}-${sha256(panel.ids.join("\n")).slice(0, 8)}`,
      title: panel.title,
      nodes: panel.ids,
      sources: panel.sources,
      diagram: panel.diagram,
    });
  }
  return chapters;
}

function plan(args) {
  const [requestPath] = positionals(args);
  const out = option(args, "--out");
  if (!requestPath || !out)
    fail("usage: plan <request.json> [--graph <g.json>] [--roadmap <r.md>] [--repo <dir>] --out <plan.json>");
  const request = readJson(requestPath);
  if (!Array.isArray(request.phases) || !request.phases.length) fail("request.phases must list at least one phase");
  const panels = request.panels ?? 12;
  if (!Number.isInteger(panels) || panels < PANELS_MIN || panels > PANELS_MAX)
    fail(`PANELS-range: ${panels} panels requested; a summary has ${PANELS_MIN} to ${PANELS_MAX}`, 1);
  const repo = option(args, "--repo", ROOT);
  const graph = loadGraph(option(args, "--graph", resolve(ROOT, "graphify-out", "graph.json")));
  const roadmap = loadRoadmap(option(args, "--roadmap", resolve(ROOT, "ROADMAP.md")));
  const { scope, firstLesson } = scopeOf(roadmap, request);
  const phaseOf = (id) => phaseOfSource(scope, graph.nodes.get(id).source_file);

  const seeds = [...resolveSeeds(graph, request.seeds || [])].filter((id) => phaseOf(id) !== undefined);
  if (!seeds.length)
    fail(`SEED-none: no in-scope node matches the seeds ${JSON.stringify(request.seeds || [])} in phases ${request.phases.join(", ")}`, 1);
  const selected = new Set(seeds);
  for (const id of seeds) for (const n of graph.neighbours.get(id)) if (phaseOf(n) !== undefined) selected.add(n);

  if (selected.size < PANELS_MIN)
    fail(`PANELS-range: the seeds reach only ${selected.size} in-scope node(s); a summary needs at least ${PANELS_MIN} panels`, 1);
  const byPhase = new Map();
  for (const id of [...selected].sort(byCode)) {
    const phase = phaseOf(id);
    if (!byPhase.has(phase)) byPhase.set(phase, []);
    byPhase.get(phase).push(graph.nodes.get(id));
  }
  const phases = [...byPhase.keys()].sort((a, b) => a - b);
  if (panels < phases.length)
    fail(`PANELS-too-few: ${panels} panels cannot give each of ${phases.length} phases (${phases.join(", ")}) a chapter`, 1);
  const grouping = chooseGrouping(phases.map((p) => byPhase.get(p)), panels);
  const lessonKey = (path) => lessonOf(path) || firstLesson.get(labOf(path)) || "";
  const adrs = adrFinder(repo);
  const gate = termGate(loadTermRegistry(repo));
  const chapters = phases.flatMap((phase) =>
    chaptersFor({ graph, slug: request.slug, topic: request.topic, phase, nodes: byPhase.get(phase), grouping, lessonKey, adrs, gate })
  );

  const { related, navigator } = traversal(graph, chapters);
  for (const panel of chapters.flatMap((c) => c.panels)) panel.related = related.get(panel.id);

  const current = currentCommit(repo);
  if (graph.builtAtCommit !== current)
    console.error(`meta-summary: warning GRAPH-stale: graph built at ${graph.builtAtCommit || "(no commit)"}, current commit is ${current || "(unknown)"}`);
  writeJson(out, {
    schema: 1,
    slug: request.slug,
    topic: request.topic,
    phases: [...request.phases].sort((a, b) => a - b),
    graph: { builtAtCommit: graph.builtAtCommit, currentCommit: current, sha256: graph.sha256, queries: request.queries || [] },
    scope,
    grouping: grouping.name,
    chapters,
    navigator,
  });
}

/**
 * Traversal over the planned nodes, from extracted edges only. Returns each
 * panel's related panels (those holding a node one extracted edge away), in
 * reading order, and the subgraph the hub's navigator draws.
 */
function traversal(graph, chapters) {
  const panels = chapters.flatMap((c) => c.panels);
  const panelOf = new Map(panels.flatMap((panel) => panel.nodes.map((id) => [id, panel.id])));
  const order = new Map(panels.map((panel, i) => [panel.id, i]));
  const related = new Map();
  for (const panel of panels) {
    const linked = new Set(panel.nodes.flatMap((id) => [...graph.neighbours.get(id)].map((n) => panelOf.get(n))));
    linked.delete(panel.id);
    linked.delete(undefined);
    related.set(panel.id, [...linked].sort((a, b) => order.get(a) - order.get(b)));
  }
  const edges = new Set();
  for (const id of panelOf.keys())
    for (const n of graph.neighbours.get(id)) if (panelOf.has(n)) edges.add(JSON.stringify([id, n].sort(byCode)));
  return {
    related,
    navigator: {
    nodes: [...panelOf.keys()].map((id) => ({ id, label: graph.nodes.get(id).label || id, source: graph.nodes.get(id).source_file })),
    edges: [...edges].sort(byCode).map((e) => JSON.parse(e)),
    },
  };
}

// ---------------------------------------------------------------- drafts

/**
 * Everything the tool reads from an Archify explainer draft, in one pass:
 * title, conclusion, panel headings, pinned revision, declared sources, and
 * which source ids each panel cites. Text before the first `##` is the
 * conclusion; its citations carry panel `null`. Code fences are skipped.
 */
function readDraft(src) {
  const clean = (s) =>
    s.replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/\{#[^}]*\}/g, "").replace(/\s+/g, " ").trim();
  const draft = {
    title: "",
    conclusion: "",
    headings: new Map(), // panel id -> heading text
    revision: "",
    sources: new Map(), // source id -> { path, url, lines, line }
    cited: [], // { panel, id, line }
    diagrams: [], // { id, panel, line }: native diagrams, each needing static exports
  };
  const conclusion = [];
  let stage = "before-title"; // -> "conclusion" -> "body"
  let panel = null;
  let fence = null;
  src.split("\n").forEach((l, i) => {
    const line = i + 1;
    if (fence) {
      const close = /^\s*(`{3,}|~{3,})\s*$/.exec(l);
      if (close && close[1][0] === fence[0] && close[1].length >= fence.length) fence = null;
      return;
    }
    const open = /^\s*(`{3,}|~{3,})/.exec(l);
    if (open) { fence = open[1]; if (stage === "conclusion") stage = "body"; return; }

    if (stage === "before-title" && /^#\s/.test(l)) { draft.title = clean(l.replace(/^#\s+/, "")); stage = "conclusion"; return; }
    if (stage === "conclusion") {
      // Archify: the first paragraph after the title is the conclusion.
      if (/^\s*$/.test(l)) { if (conclusion.length) stage = "body"; }
      else if (/^\s*[@#|-]/.test(l)) stage = "body";
      else conclusion.push(l);
    }

    const decl = /^\s*@source\s+(\S+)/.exec(l);
    if (decl) {
      draft.sources.set(decl[1], { path: directiveArg(l, "path"), url: directiveArg(l, "url"), lines: directiveArg(l, "lines"), line });
      return;
    }
    if (/^\s*@meta\b/.test(l)) draft.revision = directiveArg(l, "repo_revision") || draft.revision;
    const heading = /^##\s+(.*?)\s*\{#([^}]+)\}\s*$/.exec(l);
    if (heading) { panel = heading[2]; draft.headings.set(panel, { title: clean(heading[1]), line }); return; }
    // Citation markers and diagram-row cells name sources; of the directives,
    // only @code does (an @diagram's source= is a spec file, not a @source).
    for (const m of l.matchAll(/\]\(source:([^)\s]+)\)|(?:^|\|)\s*source:([^\s|]+)/g))
      draft.cited.push({ panel, id: m[1] || m[2], line });
    if (/^\s*@code\b/.test(l) && directiveArg(l, "source"))
      draft.cited.push({ panel, id: directiveArg(l, "source"), line });
    const diagram = /^\s*@(architecture|workflow|sequence|dataflow|lifecycle|erd|tree|class|timeline|waterfall|diagram)\b/.exec(l);
    if (diagram) {
      draft.diagrams.push({ id: directiveArg(l, "id") || "", panel, line });
    }
  });
  draft.conclusion = clean(conclusion.join(" "));
  return draft;
}

// ---------------------------------------------------------------- check

const finding = (rule, chapter, panel, line, msg) => ({ sev: "ERROR", rule, chapter, panel, line, msg });

function checkChapter(chapter, draft, scope) {
  const findings = [];
  const add = (rule, panel, line, msg) => findings.push(finding(rule, chapter.id, panel, line, msg));
  const allowed = new Map(chapter.panels.map((p) => [p.id, new Set(p.sources)]));
  const chapterSources = new Set(chapter.panels.flatMap((p) => p.sources));
  const { sources, cited, headings } = draft;

  // Every plan panel has its heading, and no heading is outside the plan,
  // because the hub links each panel by its id. A wrong count is one fault,
  // reported once; a right count with a wrong id names the id.
  const missing = chapter.panels.filter((p) => !headings.has(p.id));
  const unknown = [...headings].filter(([id]) => !allowed.has(id));
  if (headings.size !== chapter.panels.length) {
    const ids = [...missing.map((p) => `missing {#${p.id}}`), ...unknown.map(([id]) => `unknown {#${id}}`)];
    add("PANEL-count", null, 0, `draft has ${headings.size} panel heading(s); the plan has ${chapter.panels.length} (${ids.join(", ")})`);
  } else {
    for (const p of missing) add("PANEL-missing", p.id, 0, `no heading anchored {#${p.id}} for plan panel "${p.title}"`);
    for (const [id, h] of unknown) add("PANEL-unknown", id, h.line, `heading {#${id}} is not a panel in the plan`);
  }

  // Exports are named by diagram id, and Archify draws at most MAX_DIAGRAMS per page.
  for (const d of draft.diagrams)
    if (!d.id) add("DIAGRAM-id", d.panel, d.line, "diagram has no id=; its static exports are named by it");
  if (draft.diagrams.length > MAX_DIAGRAMS)
    add("DIAGRAM-count", null, draft.diagrams[MAX_DIAGRAMS].line, `${draft.diagrams.length} diagrams; a chapter page holds at most ${MAX_DIAGRAMS}`);

  // Every declared source must be one the plan allows somewhere in the chapter,
  // and a source from another phase is named as such.
  for (const [id, s] of sources) {
    if (s.path && chapterSources.has(s.path)) continue;
    const phase = s.path ? phaseOfSource(scope, s.path) : undefined;
    if (phase !== undefined && phase !== chapter.phase)
      add("SCOPE-phase", null, s.line, `source "${id}" (${s.path}) belongs to phase ${phase}; this chapter is phase ${chapter.phase}`);
    else add("SCOPE-source", null, s.line, `source "${id}" (${s.path || s.url}) is not in the plan for this chapter`);
  }
  // Every citation must name a source its own panel may cite.
  for (const c of cited) {
    const s = sources.get(c.id);
    if (!s) { add("SOURCE-undeclared", c.panel, c.line, `source "${c.id}" is cited but never declared`); continue; }
    if (!s.path || !chapterSources.has(s.path)) continue; // already reported above
    const ok = c.panel === null ? true : allowed.get(c.panel)?.has(s.path);
    if (!ok) add("SCOPE-source", c.panel, c.line, `panel cites "${s.path}", which the plan gives to another panel`);
  }
  return findings;
}

/**
 * Every `lines=start:end` must exist in its file at the draft's pinned
 * revision, read from git in `repo`, so a citation never points past the code.
 */
function checkLines(chapter, draft, repo) {
  const ranged = [...draft.sources].filter(([, s]) => s.path && s.lines);
  if (!ranged.length) return [];
  const rev = draft.revision;
  const resolves = rev && git(repo, "cat-file", "-e", `${rev}^{commit}`).status === 0;
  if (!resolves)
    return [finding("SOURCE-revision", chapter.id, null, 0, `repo_revision "${rev}" is not a commit in ${repo}`)];
  const findings = [];
  for (const [id, s] of ranged) {
    const m = /^(\d+)(?::(\d+))?$/.exec(s.lines);
    const shown = git(repo, "show", `${rev}:${s.path}`);
    const count = shown.status === 0 ? shown.stdout.replace(/\n$/, "").split("\n").length : 0;
    const [start, end] = m ? [Number(m[1]), Number(m[2] ?? m[1])] : [0, 0];
    if (shown.status !== 0)
      findings.push(finding("SOURCE-lines", chapter.id, null, s.line, `source "${id}": ${s.path} does not exist at ${rev.slice(0, 12)}`));
    else if (!m || start < 1 || end < start || end > count)
      findings.push(finding("SOURCE-lines", chapter.id, null, s.line, `source "${id}": lines=${s.lines} is outside ${s.path} (${count} lines at ${rev.slice(0, 12)})`));
  }
  return findings;
}

/** Check every chapter of a plan against its draft in `dir`. Shared by check and hub. */
function checkPlan(planDoc, dir, repo) {
  const findings = [];
  const drafts = new Map(); // chapter id -> parsed draft
  const registry = loadTermRegistry(repo);
  const gate = termGate(registry);
  const used = termsUsed(registry);
  const labels = []; // { chapter, panel, line, table }
  for (const chapter of planDoc.chapters) {
    const draftPath = join(dir, chapter.draft);
    if (!existsSync(draftPath)) {
      findings.push(finding("DRAFT-missing", chapter.id, null, 0, `no draft at ${chapter.draft}`));
      continue;
    }
    const src = readFileSync(draftPath, "utf8");
    const draft = readDraft(src);
    drafts.set(chapter.id, draft);
    findings.push(...checkChapter(chapter, draft, planDoc.scope), ...checkLines(chapter, draft, repo));

    // Prose rules: the term gate here, then the linter's own errors (banned
    // words, coinages, sentence rules) under the linter's rule ids.
    const starts = [...draft.headings].map(([id, h]) => [h.line, id]).sort((a, b) => a[0] - b[0]);
    const panelAt = (line) => starts.filter(([l]) => l <= line).at(-1)?.[1] ?? null;
    draft.terms = new Map(); // panel id, or null for the conclusion -> registry slugs it uses
    for (const b of draftBlocks(src)) {
      const panel = panelAt(b.line);
      if (!draft.terms.has(panel)) draft.terms.set(panel, new Set());
      for (const slug of used(b.raw)) draft.terms.get(panel).add(slug);
      for (const t of gate(b.raw)) findings.push(finding("TERM-1", chapter.id, panel, b.line, t.msg));
      // A label inside a code span is an identifier, so only the prose around it counts.
      if (STATUS_LABEL.test(withoutCode(b.raw))) labels.push({ chapter, panel, line: b.line, table: b.table });
    }
    for (const f of lint(draftPath, []).findings)
      if (f.sev === "ERROR") findings.push(finding(f.rule, chapter.id, panelAt(f.line), f.line, f.msg));
  }
  findings.push(...statusLabels(planDoc, labels));

  // One summary, one pinned commit: the manifest's revision then means every source.
  const pinned = [...drafts.values()][0]?.revision;
  for (const [id, draft] of drafts)
    if (draft.revision && draft.revision !== pinned)
      findings.push(finding("REVISION-mixed", id, null, 0, `repo_revision ${draft.revision.slice(0, 12)} differs from the first chapter's ${pinned.slice(0, 12)}`));
  return { findings, drafts, registry };
}

/**
 * Status labels may appear in one table only, the last one in the last panel
 * of the last chapter. Every other label is a finding.
 */
function statusLabels(planDoc, labels) {
  const lastChapter = planDoc.chapters.at(-1);
  const lastPanel = lastChapter?.panels.at(-1)?.id;
  const closing = labels
    .filter((l) => l.chapter === lastChapter && l.panel === lastPanel && l.table)
    .map((l) => l.table)
    .sort((a, b) => a - b)
    .at(-1);
  return labels
    .filter((l) => !(l.chapter === lastChapter && l.table && l.table === closing))
    .map((l) => finding("PARA-6", l.chapter.id, l.panel, l.line,
      "a status label outside the one closing table in the last panel of the summary"));
}

const formatFinding = (f) => `${f.rule}  ${f.chapter}${f.panel ? "#" + f.panel : ""}:${f.line}  ${f.msg}`;

function check(args) {
  const [planPath, dir] = positionals(args);
  if (!planPath || !dir) fail("usage: check <plan.json> <chapter-dir> [--repo <dir>] [--json]");
  const { findings } = checkPlan(readJson(planPath), dir, option(args, "--repo", ROOT));
  if (args.includes("--json")) {
    console.log(JSON.stringify({ errors: findings.length, findings }, null, 2));
  } else {
    for (const f of findings) console.log(formatFinding(f));
    console.log(`${findings.length} error(s).`);
  }
  process.exit(findings.length ? 1 : 0);
}

// ---------------------------------------------------------------- hub

const escapeHtml = (s) =>
  String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/**
 * A finalize receipt passes only if it says so, names the page's exact bytes,
 * and names the draft's exact bytes, so the hub's text is what was delivered.
 */
function receiptProblem(chapterId, receiptPath, htmlPath, draftPath) {
  const problem = (rule, msg) => finding(rule, chapterId, null, 0, msg);
  if (!existsSync(htmlPath)) return problem("PAGE-missing", `no chapter page at ${htmlPath}`);
  if (!existsSync(receiptPath)) return problem("RECEIPT-missing", `no finalize receipt at ${receiptPath}`);
  let r;
  try { r = readJson(receiptPath); } catch { return problem("RECEIPT-missing", `unreadable finalize receipt at ${receiptPath}`); }
  if (r.ok !== true || r.status !== "pass")
    return problem("RECEIPT-failing", `finalize receipt at ${receiptPath} is not passing (status ${r.status})`);
  if (r.artifact?.sha256 !== sha256(readFileSync(htmlPath)))
    return problem("RECEIPT-page", `finalize receipt at ${receiptPath} names other bytes than ${htmlPath}`);
  if (r.specification?.sha256 !== sha256(readFileSync(draftPath)))
    return problem("RECEIPT-draft", `finalize receipt at ${receiptPath} was made from another draft than ${draftPath}`);
  return null;
}

function hub(args) {
  const [planPath, dir] = positionals(args);
  const out = option(args, "--out");
  if (!planPath || !dir || !out) fail("usage: hub <plan.json> <chapter-dir> [--repo <dir>] --out <dir>");
  const planDoc = readJson(planPath);
  const rel = (file) => slashed(relative(out, join(dir, file)));

  // Check every chapter before writing anything: a broken summary must not look finished.
  const repo = option(args, "--repo", ROOT);
  const { findings, drafts, registry } = checkPlan(planDoc, dir, repo);
  const chapters = [];
  for (const chapter of planDoc.chapters) {
    if (!drafts.has(chapter.id)) continue; // DRAFT-missing is already a finding
    const html = `${chapter.id}.html`;
    const receipt = `${chapter.id}.finalize-summary.json`;
    const problem = receiptProblem(chapter.id, join(dir, receipt), join(dir, html), join(dir, chapter.draft));
    if (problem) findings.push(problem);
    else chapters.push({ chapter, html, receipt, text: drafts.get(chapter.id) });
    // Every native diagram has static light and dark exports beside the chapter, for print.
    for (const d of drafts.get(chapter.id).diagrams)
      for (const theme of ["light", "dark"])
        if (!existsSync(join(dir, exportOf(chapter.id, d.id, theme))))
          findings.push(finding("EXPORT-missing", chapter.id, d.panel, d.line, `diagram "${d.id}" has no ${theme} export at ${exportOf(chapter.id, d.id, theme)}`));
  }
  if (findings.length) fail(findings.map(formatFinding).join("\n"), 1);

  // Reading order runs through every panel of every chapter; prev and next follow it.
  const reading = planDoc.chapters.flatMap((c) => c.panels.map((p) => p.id));
  const step = (id, by) => reading[reading.indexOf(id) + by] ?? null;
  const panelTerms = (text, id) => [...(text.terms.get(id) || [])].sort(byCode);
  const manifestChapters = chapters.map(({ chapter, html, receipt, text }) => ({
    id: chapter.id,
    phase: chapter.phase,
    title: text.title || chapter.title,
    file: rel(html),
    receipt: rel(receipt),
    diagrams: text.diagrams.map((d) => ({
      id: d.id,
      panel: d.panel,
      light: rel(exportOf(chapter.id, d.id, "light")),
      dark: rel(exportOf(chapter.id, d.id, "dark")),
    })),
    panels: chapter.panels.map((p) => ({
      id: p.id,
      title: text.headings.get(p.id).title,
      nodes: p.nodes,
      sources: p.sources,
      terms: panelTerms(text, p.id),
      prev: step(p.id, -1),
      next: step(p.id, 1),
      related: p.related || [],
    })),
  }));
  const panels = manifestChapters.flatMap((c) => c.panels.map((p) => ({ ...p, href: `${c.file}#${p.id}` })));
  const panelById = new Map(panels.map((p) => [p.id, p]));

  // The glossary holds every registered term the summary uses, in the
  // registry's own words. Terms used only in a conclusion list no panel.
  const usedSlugs = new Set(chapters.flatMap(({ text }) => [...text.terms.values()].flatMap((set) => [...set])));
  const glossary = registry
    .filter((t) => usedSlugs.has(t.slug))
    .sort((a, b) => byCode(a.slug, b.slug))
    .map((t) => ({
      slug: t.slug,
      term: t.term,
      lesson: t.lesson,
      definition: t.definition,
      panels: panels.filter((p) => p.terms.includes(t.slug)).map((p) => p.id),
    }));

  const navigator = {
    nodes: (planDoc.navigator?.nodes || []).map((n) => ({
      ...n,
      panels: panels.filter((p) => p.nodes.includes(n.id)).map((p) => p.id),
    })),
    edges: planDoc.navigator?.edges || [],
  };

  const manifest = {
    schema: 1,
    slug: planDoc.slug,
    topic: planDoc.topic,
    phases: planDoc.phases,
    graph: planDoc.graph,
    revision: chapters[0]?.text.revision || "",
    chapters: manifestChapters,
    glossary,
    navigator,
    // Every shipped lesson in scope, cited or not: the staleness mode compares this list with the roadmap.
    lessonsCovered: Object.keys(planDoc.scope.lessons).sort(byCode),
    range: planDoc.scope.range,
  };

  const conclusions = new Map(chapters.map(({ chapter, text }) => [chapter.id, text.conclusion]));
  mkdirSync(out, { recursive: true });
  writeFileSync(join(out, "index.html"), hubPage(manifest, conclusions, panelById, lessonLink(repo, out)));
  writeJson(join(out, "manifest.json"), manifest);
}

/** Where the skill's export step writes a chapter diagram's static SVG, relative to the chapter folder. */
const exportOf = (chapterId, diagramId, theme) => `${chapterId}.diagrams/${diagramId}-${theme}.svg`;

/** A link from the hub to the lesson page that introduced a term, or null when it does not exist. */
function lessonLink(repo, out) {
  const dir = join(repo, "lessons");
  const files = existsSync(dir) ? readdirSync(dir) : [];
  return (lesson) => {
    const file = lesson && files.find((f) => f.startsWith(`${lesson}-`) && f.endsWith(".html"));
    return file ? slashed(relative(out, join(dir, file))) : null;
  };
}

/** Escaped text with Markdown code spans as <code>. */
const inlineHtml = (s) => escapeHtml(s).replace(/`([^`]+)`/g, "<code>$1</code>");

/**
 * The navigator: the in-scope subgraph drawn on a circle in reading order.
 * Every node is a link to its entry, which lists the panels covering it.
 * Drawn as inline SVG so the page needs no script and no network.
 */
function navigatorSvg({ nodes, edges }) {
  const size = 560;
  const c = size / 2;
  const r = nodes.length > 1 ? c - 130 : 0;
  const at = new Map(nodes.map((n, i) => {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / nodes.length;
    return [n.id, [+(c + r * Math.cos(a)).toFixed(1), +(c + r * Math.sin(a)).toFixed(1)]];
  }));
  const short = (s) => (s.length > 26 ? `${s.slice(0, 25)}…` : s);
  const lines = edges.map(([a, b]) => `<line x1="${at.get(a)[0]}" y1="${at.get(a)[1]}" x2="${at.get(b)[0]}" y2="${at.get(b)[1]}"/>`);
  const dots = nodes.map((n) => {
    const [x, y] = at.get(n.id);
    const anchor = x > c + 1 ? "start" : x < c - 1 ? "end" : "middle";
    const dx = anchor === "start" ? 10 : anchor === "end" ? -10 : 0;
    const dy = anchor === "middle" ? (y < c ? -12 : 20) : 4;
    return `<a href="#node-${escapeHtml(n.id)}"><title>${escapeHtml(n.label)}</title><circle cx="${x}" cy="${y}" r="7"/><text x="${x + dx}" y="${y + dy}" text-anchor="${anchor}">${escapeHtml(short(n.label))}</text></a>`;
  });
  return `<svg viewBox="0 0 ${size} ${size}" role="img" aria-label="Graph of the summary's nodes">
    <g class="edges">${lines.join("")}</g>
    <g class="nodes">
    ${dots.join("\n    ")}
    </g>
  </svg>`;
}

/**
 * The hub page: conclusion, contents, panel index, navigator and glossary.
 * Every list entry sits on one line with an id, so each panel, node and term
 * can be linked and traversed. Offline: no script, no external resource.
 */
function hubPage(manifest, conclusions, panelById, lessonHref) {
  // Two kinds of panel link: to the panel's text in its chapter page, and to its entry in this page's panel index.
  const toChapter = (id, cls) => `<a class="${cls}" href="${escapeHtml(panelById.get(id).href)}">${inlineHtml(panelById.get(id).title)}</a>`;
  const toEntry = (id, cls, text = inlineHtml(panelById.get(id).title)) => `<a class="${cls}" href="#panel-${escapeHtml(id)}">${text}</a>`;
  const entry = (c) => {
    const items = c.panels
      .map((p) => `<li><a href="${escapeHtml(c.file)}#${escapeHtml(p.id)}">${inlineHtml(p.title)}</a></li>`)
      .join("\n        ");
    return `<li><a href="${escapeHtml(c.file)}">${inlineHtml(c.title)}</a>
      <p>${escapeHtml(conclusions.get(c.id))}</p>
      <ol>
        ${items}
      </ol></li>`;
  };
  // One section per phase; its heading marks where the summary crosses into that phase.
  const contents = [...new Set(manifest.chapters.map((c) => c.phase))]
    .map((phase) => `<section class="phase" id="phase-${phase}">
    <h3 class="phase-marker">Phase ${phase}</h3>
    <ol>
    ${manifest.chapters.filter((c) => c.phase === phase).map(entry).join("\n    ")}
    </ol>
  </section>`)
    .join("\n  ");

  const labelOf = new Map(manifest.navigator.nodes.map((n) => [n.id, n.label]));
  const panelItems = [...panelById.values()].map((p) => {
    const parts = [toChapter(p.id, "chapter")];
    parts.push(`Covers: ${p.nodes.map((n) => `<a class="node" href="#node-${escapeHtml(n)}">${escapeHtml(labelOf.get(n) || n)}</a>`).join(", ")}`);
    if (p.related.length) parts.push(`Related: ${p.related.map((id) => toEntry(id, "related")).join(", ")}`);
    const steps = [p.prev && toEntry(p.prev, "prev", "Previous"), p.next && toEntry(p.next, "next", "Next")];
    parts.push(steps.filter(Boolean).join(" "));
    return `<li id="panel-${escapeHtml(p.id)}">${parts.join(" · ")}</li>`;
  });

  const nodeItems = manifest.navigator.nodes.map((n) =>
    `<li id="node-${escapeHtml(n.id)}"><strong>${escapeHtml(n.label)}</strong> <code>${escapeHtml(n.source)}</code>: ${n.panels.map((id) => toChapter(id, "panel")).join(", ")}</li>`);

  const termItems = manifest.glossary.map((g) => {
    const href = lessonHref(g.lesson);
    const lesson = href ? `<a class="lesson" href="${escapeHtml(href)}">lesson ${escapeHtml(g.lesson)}</a>` : `lesson ${escapeHtml(g.lesson)}`;
    const uses = g.panels.map((id) => toChapter(id, "panel"));
    return `<li id="term-${escapeHtml(g.slug)}"><dfn>${escapeHtml(g.term)}</dfn>: ${inlineHtml(g.definition)} Introduced in ${lesson}.${uses.length ? ` Used in: ${uses.join(", ")}.` : ""}</li>`;
  });

  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escapeHtml(manifest.topic)}</title>
<style>
  :root { color-scheme: light dark; font: 16px/1.5 system-ui, sans-serif; --fg: #1d1d1f; --bg: #fdfdfc; --muted: #6b6b70; --accent: #1f5fbf; --mark: #fff3c4; }
  @media (prefers-color-scheme: dark) {
    :root { --fg: #e8e8ea; --bg: #17181a; --muted: #9a9aa2; --accent: #8db8ff; --mark: #3b3420; }
  }
  body { max-width: 46rem; margin: 2rem auto; padding: 0 1rem; color: var(--fg); background: var(--bg); }
  a { color: var(--accent); }
  li { margin: 0.3rem 0; }
  :target { background: var(--mark); outline: 2px solid var(--mark); }
  svg { width: 100%; height: auto; font-size: 11px; }
  svg line { stroke: var(--muted); stroke-width: 1; }
  svg circle { fill: var(--accent); }
  svg text { fill: var(--fg); }
  svg a:hover circle, svg a:focus circle { r: 10; }
  code { font-size: 0.9em; }
</style>
</head>
<body>
<header>
  <h1>${escapeHtml(manifest.topic)}</h1>
  ${[...conclusions.values()].map((text) => `<p class="conclusion">${escapeHtml(text)}</p>`).join("\n  ")}
</header>
<nav aria-label="Contents">
  <h2>Contents</h2>
  ${contents}
</nav>
<section id="panels">
  <h2>Panels</h2>
  <ol>
  ${panelItems.join("\n  ")}
  </ol>
</section>
<section id="navigator">
  <h2>Graph</h2>
  ${navigatorSvg(manifest.navigator)}
  <ul>
  ${nodeItems.join("\n  ")}
  </ul>
</section>
<section id="glossary">
  <h2>Glossary</h2>
  <ul>
  ${termItems.join("\n  ")}
  </ul>
</section>
</body>
</html>
`;
}

// ---------------------------------------------------------------- stale

/** True when `older` is a strict ancestor of `newer` in `repo`; null when git cannot tell. */
function isOlder(repo, older, newer) {
  if (older === newer) return false;
  const r = git(repo, "merge-base", "--is-ancestor", older, newer);
  return r.status === 0 ? true : r.status === 1 ? false : null;
}

/**
 * List summaries the course has moved past, and never rebuild or write
 * anything. A summary is stale when one of its phases has a shipped lesson
 * inside its range that `lessonsCovered` lacks, or when its graph commit is
 * older than the latest graph build. Where git cannot order the two commits,
 * a difference counts as older.
 */
function stale(args) {
  const summariesDir = option(args, "--summaries", resolve(ROOT, "summaries"));
  const roadmapPath = option(args, "--roadmap", resolve(ROOT, "ROADMAP.md"));
  const graphPath = option(args, "--graph", resolve(ROOT, "graphify-out", "graph.json"));
  const repo = option(args, "--repo", ROOT);

  const manifests = existsSync(summariesDir)
    ? readdirSync(summariesDir).sort(byCode).map((d) => join(summariesDir, d, "manifest.json")).filter((m) => existsSync(m))
    : [];
  const shown = (path) => slashed(relative(ROOT, path));
  const found = [];
  const findings = [];
  if (manifests.length) {
    if (!existsSync(roadmapPath)) fail(`no roadmap at ${roadmapPath}`);
    const roadmap = loadRoadmap(roadmapPath);
    let latest = "";
    try { latest = readJson(graphPath).built_at_commit || ""; } catch { /* reported below */ }
    if (!latest)
      console.error(`meta-summary: warning GRAPH-unknown: no built-at commit in ${graphPath}; the graph check is skipped`);

    for (const path of manifests) {
      let m;
      try {
        m = readJson(path);
        if (!m.slug || !Array.isArray(m.phases) || !Array.isArray(m.lessonsCovered) || !m.graph)
          throw new Error("missing slug, phases, lessonsCovered or graph");
      } catch (e) {
        findings.push({ sev: "ERROR", rule: "MANIFEST-unreadable", manifest: shown(path), msg: e.message });
        continue;
      }
      const covered = new Set(m.lessonsCovered);
      const lessons = [...roadmap]
        .filter(([id, l]) => l.shipped && m.phases.includes(l.phase) && !covered.has(id) && inRange(id, m.range))
        .map(([id]) => id)
        .sort(byCode);
      const summaryCommit = m.graph.builtAtCommit || "";
      const graphRebuilt = Boolean(latest) && summaryCommit !== latest && isOlder(repo, summaryCommit, latest) !== false;
      if (!lessons.length && !graphRebuilt) continue;
      found.push({
        slug: m.slug,
        manifest: shown(path),
        lessons,
        graph: graphRebuilt ? { summary: summaryCommit, latest } : null,
      });
    }
  }

  if (args.includes("--json")) {
    console.log(JSON.stringify({ stale: found, findings, checked: manifests.length }, null, 2));
  } else {
    for (const f of findings) console.log(`${f.rule}  ${f.manifest}  ${f.msg}`);
    for (const s of found) {
      const why = [
        s.lessons.length ? `shipped since: ${s.lessons.join(", ")}` : "",
        s.graph ? `graph rebuilt at ${s.graph.latest.slice(0, 12)} (summary from ${s.graph.summary.slice(0, 12)})` : "",
      ].filter(Boolean).join("; ");
      console.log(`STALE ${s.slug}: ${why}`);
    }
    console.log(`${found.length} stale of ${manifests.length} summar${manifests.length === 1 ? "y" : "ies"}.`);
  }
  process.exit(findings.length ? 1 : 0);
}

// ---------------------------------------------------------------- main

const [command, ...rest] = process.argv.slice(2);
const commands = { plan, check, hub, stale };
if (!commands[command]) fail(`unknown command "${command ?? ""}"; expected plan, check, hub or stale`);
commands[command](rest);

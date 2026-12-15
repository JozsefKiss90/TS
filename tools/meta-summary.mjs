#!/usr/bin/env node
// meta-summary — plans, checks and assembles a meta-lesson summary.
//
//   node tools/meta-summary.mjs plan  <request.json> [--graph <graph.json>] --out <plan.json>
//   node tools/meta-summary.mjs check <plan.json> <chapter-dir> [--json]
//   node tools/meta-summary.mjs hub   <plan.json> <chapter-dir> --out <dir>
//
// A summary collects what shipped lessons teach about one topic. The Graphify
// graph supplies its structure, and Archify renders each chapter. This tool
// holds every rule a summary must meet; the meta-summary skill holds only the
// procedure. Spec: .scratch/meta-lesson-summaries/spec.md
//
// The tool reads the graph and never writes it. No dependencies. Node 18+.

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join, relative, resolve } from "node:path";

const ROOT = resolve(process.argv[1], "..", "..");

// ---------------------------------------------------------------- utilities

const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");
const readJson = (path) => JSON.parse(readFileSync(path, "utf8"));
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

/** Positional arguments: everything that is not an option or its value. */
function positionals(args) {
  const out = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i].startsWith("--")) { if (args[i] !== "--json") i++; continue; }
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

// ---------------------------------------------------------------- plan

/**
 * A seed is an exact node id, or a vocabulary token matched against node
 * labels as a whole word, case ignored ("walkTrace" finds "walkTrace()").
 */
function resolveSeeds(graph, seeds) {
  const found = new Set();
  for (const seed of seeds) {
    if (graph.nodes.has(seed)) { found.add(seed); continue; }
    const token = seed.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const word = new RegExp(`(^|[^a-z0-9_])${token}($|[^a-z0-9_])`);
    for (const [id, node] of graph.nodes) {
      if (word.test((node.norm_label || node.label || "").toLowerCase())) found.add(id);
    }
  }
  return found;
}

/** Split nodes, in a stable order, into at most `count` contiguous panels. */
function panelsFor(chapterId, nodes, count) {
  const ordered = [...nodes].sort(
    (a, b) => a.source_file.localeCompare(b.source_file) || a.id.localeCompare(b.id)
  );
  const k = Math.max(1, Math.min(count, ordered.length));
  const panels = [];
  for (let i = 0; i < k; i++) {
    const group = ordered.slice(Math.floor((i * ordered.length) / k), Math.floor(((i + 1) * ordered.length) / k));
    const ids = group.map((n) => n.id).sort();
    panels.push({
      // Derived from the node ids, so a rebuild over unchanged nodes keeps it.
      id: `${chapterId}-${sha256(ids.join("\n")).slice(0, 8)}`,
      title: group[0].label,
      nodes: ids,
      sources: [...new Set(group.map((n) => n.source_file))].sort(),
    });
  }
  return panels;
}

function plan(args) {
  const [requestPath] = positionals(args);
  const out = option(args, "--out");
  if (!requestPath || !out) fail("usage: plan <request.json> [--graph <graph.json>] --out <plan.json>");
  const request = readJson(requestPath);
  const graph = loadGraph(option(args, "--graph", resolve(ROOT, "graphify-out", "graph.json")));

  const seeds = resolveSeeds(graph, request.seeds || []);
  const selected = new Set(seeds);
  for (const id of seeds) for (const n of graph.neighbours.get(id)) selected.add(n);

  const phase = request.phases[0];
  const chapterId = `${request.slug}-phase-${phase}`;
  const nodes = [...selected].map((id) => graph.nodes.get(id));
  writeJson(out, {
    schema: 1,
    slug: request.slug,
    topic: request.topic,
    phases: request.phases,
    graph: { builtAtCommit: graph.builtAtCommit, sha256: graph.sha256, queries: request.queries || [] },
    chapters: [
      {
        id: chapterId,
        phase,
        title: request.topic,
        draft: `${chapterId}.archify.md`,
        panels: panelsFor(chapterId, nodes, request.panels ?? 12),
      },
    ],
  });
}

// ---------------------------------------------------------------- check

/**
 * Read what `check` needs from an Archify explainer draft: the declared
 * sources, and which source ids each panel cites. Text before the first `##`
 * is the conclusion, recorded under panel `null`.
 */
function readDraft(src) {
  const sources = new Map(); // source id -> { path, url, line }
  const cited = []; // { panel, id, line }
  let panel = null;
  src.split("\n").forEach((l, i) => {
    const line = i + 1;
    const decl = /^\s*@source\s+(\S+)(.*)$/.exec(l);
    if (decl) {
      const arg = (k) => (new RegExp(`\\b${k}=("(?:[^"\\\\]|\\\\.)*"|\\S+)`).exec(decl[2]) || [])[1];
      const unquote = (v) => (v && v.startsWith('"') ? JSON.parse(v) : v);
      sources.set(decl[1], { path: unquote(arg("path")), url: unquote(arg("url")), line });
      return;
    }
    const heading = /^##\s.*\{#([^}]+)\}\s*$/.exec(l);
    if (heading) { panel = heading[1]; return; }
    // Citation markers, diagram-row cells and @code arguments all name sources.
    for (const m of l.matchAll(/\]\(source:([^)\s]+)\)|(?:^|\|)\s*source:([^\s|]+)|\bsource=(\S+)/g))
      cited.push({ panel, id: m[1] || m[2] || m[3], line });
  });
  return { sources, cited };
}

function checkChapter(chapter, src) {
  const findings = [];
  const add = (rule, panel, line, msg) => findings.push({ rule, chapter: chapter.id, panel, line, msg });
  const allowed = new Map(chapter.panels.map((p) => [p.id, new Set(p.sources)]));
  const chapterSources = new Set(chapter.panels.flatMap((p) => p.sources));
  const { sources, cited } = readDraft(src);

  // Every declared source must be one the plan allows somewhere in the chapter.
  for (const [id, s] of sources) {
    if (!s.path || !chapterSources.has(s.path))
      add("SCOPE-source", null, s.line, `source "${id}" (${s.path || s.url}) is not in the plan for this chapter`);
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

function check(args) {
  const [planPath, dir] = positionals(args);
  if (!planPath || !dir) fail("usage: check <plan.json> <chapter-dir> [--json]");
  const planDoc = readJson(planPath);
  const findings = [];
  for (const chapter of planDoc.chapters) {
    const draftPath = join(dir, chapter.draft);
    if (!existsSync(draftPath)) {
      findings.push({ rule: "DRAFT-missing", chapter: chapter.id, panel: null, line: 0, msg: `no draft at ${chapter.draft}` });
      continue;
    }
    findings.push(...checkChapter(chapter, readFileSync(draftPath, "utf8")));
  }
  if (args.includes("--json")) {
    console.log(JSON.stringify({ errors: findings.length, findings }, null, 2));
  } else {
    for (const f of findings) console.log(`${f.rule}  ${f.chapter}${f.panel ? "#" + f.panel : ""}:${f.line}  ${f.msg}`);
    console.log(`${findings.length} error(s).`);
  }
  process.exit(findings.length ? 1 : 0);
}

// ---------------------------------------------------------------- hub

const escapeHtml = (s) =>
  String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/** What the hub shows from a draft: title, conclusion, panel headings, revision. */
function readDraftText(src) {
  const lines = src.split("\n");
  const clean = (s) => s.replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/\{#[^}]*\}/g, "").replace(/\s+/g, " ").trim();
  const h1 = lines.findIndex((l) => /^#\s/.test(l));
  const title = h1 >= 0 ? clean(lines[h1].replace(/^#\s+/, "")) : "";
  // The conclusion is the first paragraph after the title (Archify's rule).
  const para = [];
  for (const l of lines.slice(h1 + 1)) {
    if (/^\s*$/.test(l)) { if (para.length) break; continue; }
    if (/^\s*[@#|-]/.test(l)) break;
    para.push(l);
  }
  const headings = new Map();
  for (const l of lines) {
    const m = /^##\s+(.*?)\s*\{#([^}]+)\}\s*$/.exec(l);
    if (m) headings.set(m[2], clean(m[1]));
  }
  const revision = (/^\s*@meta\b.*\brepo_revision=(\S+)/m.exec(src) || [])[1] || "";
  return { title, conclusion: clean(para.join(" ")), headings, revision };
}

/** A finalize receipt passes only if it says so and names these exact HTML bytes. */
function receiptProblem(receiptPath, htmlPath) {
  if (!existsSync(htmlPath)) return `no chapter page at ${htmlPath}`;
  if (!existsSync(receiptPath)) return `no finalize receipt at ${receiptPath}`;
  let r;
  try { r = readJson(receiptPath); } catch { return `unreadable finalize receipt at ${receiptPath}`; }
  if (r.ok !== true || r.status !== "pass") return `finalize receipt at ${receiptPath} is not passing (status ${r.status})`;
  if (r.artifact?.sha256 !== sha256(readFileSync(htmlPath)))
    return `finalize receipt at ${receiptPath} names other bytes than ${htmlPath}`;
  return null;
}

const lessonOf = (path) => (/^lessons\/(\d{4}[a-z]?)-/.exec(path) || [])[1];

function hub(args) {
  const [planPath, dir] = positionals(args);
  const out = option(args, "--out");
  if (!planPath || !dir || !out) fail("usage: hub <plan.json> <chapter-dir> --out <dir>");
  const planDoc = readJson(planPath);
  const rel = (file) => relative(out, join(dir, file)).split("\\").join("/");

  // Validate every chapter before writing anything: a broken summary must not look finished.
  const chapters = [];
  const problems = [];
  for (const chapter of planDoc.chapters) {
    const draftPath = join(dir, chapter.draft);
    const html = `${chapter.id}.html`;
    const receipt = `${chapter.id}.finalize-summary.json`;
    const problem = !existsSync(draftPath) ? `no draft at ${draftPath}` : receiptProblem(join(dir, receipt), join(dir, html));
    if (problem) { problems.push(problem); continue; }
    chapters.push({ chapter, html, receipt, text: readDraftText(readFileSync(draftPath, "utf8")) });
  }
  if (problems.length) fail(problems.join("\n"), 1);

  const manifest = {
    schema: 1,
    slug: planDoc.slug,
    topic: planDoc.topic,
    phases: planDoc.phases,
    graph: planDoc.graph,
    revision: chapters[0]?.text.revision || "",
    chapters: chapters.map(({ chapter, html, receipt, text }) => ({
      id: chapter.id,
      phase: chapter.phase,
      title: text.title || chapter.title,
      file: rel(html),
      receipt: rel(receipt),
      panels: chapter.panels.map((p) => ({
        id: p.id,
        title: text.headings.get(p.id) || p.title,
        nodes: p.nodes,
        sources: p.sources,
        terms: [],
      })),
    })),
    glossary: [],
    lessonsCovered: [
      ...new Set(planDoc.chapters.flatMap((c) => c.panels.flatMap((p) => p.sources.map(lessonOf))).filter(Boolean)),
    ].sort(),
  };

  const contents = manifest.chapters
    .map((c, i) => {
      const panels = c.panels
        .map((p) => `<li><a href="${escapeHtml(c.file)}#${escapeHtml(p.id)}">${escapeHtml(p.title)}</a></li>`)
        .join("\n        ");
      return `<li><a href="${escapeHtml(c.file)}">${escapeHtml(c.title)}</a>
      <p>${escapeHtml(chapters[i].text.conclusion)}</p>
      <ol>
        ${panels}
      </ol></li>`;
    })
    .join("\n    ");
  const page = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escapeHtml(manifest.topic)}</title>
<style>
  :root { color-scheme: light dark; font: 16px/1.5 system-ui, sans-serif; }
  body { max-width: 46rem; margin: 2rem auto; padding: 0 1rem; }
  a { color: LinkText; }
</style>
</head>
<body>
<header>
  <h1>${escapeHtml(manifest.topic)}</h1>
  ${chapters.map((c) => `<p class="conclusion">${escapeHtml(c.text.conclusion)}</p>`).join("\n  ")}
</header>
<nav aria-label="Contents">
  <h2>Contents</h2>
  <ol>
    ${contents}
  </ol>
</nav>
</body>
</html>
`;
  mkdirSync(out, { recursive: true });
  writeFileSync(join(out, "index.html"), page);
  writeJson(join(out, "manifest.json"), manifest);
}

// ---------------------------------------------------------------- main

const [command, ...rest] = process.argv.slice(2);
const commands = { plan, check, hub };
if (!commands[command]) fail(`unknown command "${command ?? ""}"; expected plan, check or hub`);
commands[command](rest);

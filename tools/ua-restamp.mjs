#!/usr/bin/env node
// Restamp the Understand Anything graphs to HEAD when nothing in scope changed.
//
// The dashboard shows a "may be stale" banner whenever a graph's recorded
// commit differs from HEAD and any file changed. It has no close button, and
// it does not apply .understandignore, so a commit to tools/ or to an
// excluded doc raises it although the graph is still accurate.
//
// This script lists the files changed since each graph's recorded commit,
// committed or not, and filters them through the plugin's own ignore rules
// (built-in defaults + .ua/.understandignore). Then:
//   - nothing in scope changed: it sets the recorded commit to HEAD, and the
//     banner goes away on the next page load.
//   - something in scope changed: it changes nothing, lists those files, and
//     exits 1. Run the refresh steps in docs/understand-anything.md instead.
//
// Usage: node tools/ua-restamp.mjs [repo-root]
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { execFileSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const root = path.resolve(process.argv[2] ?? ".");
const uaDir = fs.existsSync(path.join(root, ".understand-anything"))
  ? path.join(root, ".understand-anything")
  : path.join(root, ".ua");

// quotePath=false: otherwise git escapes non-ASCII names and the filter misses them.
const git = (...args) =>
  execFileSync("git", ["-C", root, "-c", "core.quotePath=false", ...args], { encoding: "utf8" }).trim();
const lines = (s) => s.split("\n").filter(Boolean);

// The plugin's core package, from the newest installed version in the cache.
function loadCore() {
  const cache = path.join(os.homedir(), ".claude", "plugins", "cache", "understand-anything", "understand-anything");
  const versions = fs.existsSync(cache)
    ? fs.readdirSync(cache).sort((a, b) => b.localeCompare(a, undefined, { numeric: true }))
    : [];
  for (const v of versions) {
    const entry = path.join(cache, v, "packages", "core", "dist", "index.js");
    if (fs.existsSync(entry)) return import(pathToFileURL(entry).href);
  }
  throw new Error(`no built @understand-anything/core under ${cache}`);
}

const { createIgnoreFilter } = await loadCore();
const filter = createIgnoreFilter(root);
const head = git("rev-parse", "HEAD");

// Working-tree changes count too: the banner reports those as well.
const working = [
  ...lines(git("diff", "--name-only", "HEAD")),
  ...lines(git("ls-files", "--others", "--exclude-standard")),
];

const targets = [
  { file: "knowledge-graph.json", read: (g) => g.project?.gitCommitHash, write: (g, h) => { g.project.gitCommitHash = h; } },
  { file: "domain-graph.json", read: (g) => g.project?.gitCommitHash, write: (g, h) => { g.project.gitCommitHash = h; } },
  { file: "meta.json", read: (g) => g.gitCommitHash, write: (g, h) => { g.gitCommitHash = h; } },
];

let blocked = false;
const updates = [];

for (const t of targets) {
  const p = path.join(uaDir, t.file);
  if (!fs.existsSync(p)) continue;
  const graph = JSON.parse(fs.readFileSync(p, "utf8"));
  const recorded = t.read(graph);
  if (!recorded) { console.log(`${t.file}: no recorded commit, skipped`); continue; }

  const changed = [...new Set([...lines(git("diff", "--name-only", recorded, "HEAD")), ...working])];
  const inScope = changed.filter((f) => !filter.isIgnored(f));

  if (recorded === head && working.length === 0) {
    console.log(`${t.file}: already at HEAD`);
  } else if (inScope.length) {
    blocked = true;
    console.log(`${t.file}: ${inScope.length} in-scope file(s) changed since ${recorded.slice(0, 7)}, not restamped`);
    for (const f of inScope) console.log(`  ${f}`);
  } else {
    updates.push({ p, graph, t });
    console.log(`${t.file}: ${changed.length} changed file(s), all excluded; ${recorded.slice(0, 7)} -> ${head.slice(0, 7)}`);
  }
}

if (blocked) {
  console.log("Nothing written. Refresh the graphs: see docs/understand-anything.md.");
  process.exit(1);
}
for (const { p, graph, t } of updates) {
  t.write(graph, head);
  fs.writeFileSync(p, JSON.stringify(graph, null, 2));
}
if (updates.length) console.log("Reload the dashboard to clear the banner.");

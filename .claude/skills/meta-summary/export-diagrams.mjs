#!/usr/bin/env node
// Export every native diagram in one chapter draft as static light and dark SVG,
// beside the chapter, where `meta-summary hub` looks for them:
//
//   <chapter-dir>/<chapter-id>.diagrams/<diagram-id>-light.svg
//   <chapter-dir>/<chapter-id>.diagrams/<diagram-id>-dark.svg
//
// Usage: node export-diagrams.mjs <archify-root> <chapter-dir>/<chapter-id>.archify.md
//
// It parses the draft with Archify's own explainer parser, so each export is the
// diagram the chapter page shows, then runs `archify export-svg` on the compiled
// spec. The parser is Archify-internal, so the version is pinned: any other
// version stops here rather than export something the page does not show.
// PINNED_ARCHIFY is the one place the pin lives; the skill points here.
// Findings name a rule id and exit 1; usage errors exit 2, as in meta-summary.

import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { basename, dirname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const PINNED_ARCHIFY = "3.3.5";

const [root, draftPath] = process.argv.slice(2);
if (!root || !draftPath || !draftPath.endsWith(".archify.md")) {
  console.error("usage: export-diagrams.mjs <archify-root> <chapter-id>.archify.md");
  process.exit(2);
}
const version = JSON.parse(readFileSync(join(root, "package.json"), "utf8")).version;
if (version !== PINNED_ARCHIFY) {
  console.error(`ARCHIFY-version: Archify ${version} found; this helper was verified against ${PINNED_ARCHIFY}. Re-verify, then update PINNED_ARCHIFY.`);
  process.exit(1);
}

const { parseExplainer } = await import(pathToFileURL(join(root, "explainer", "parse.mjs")).href);
const draft = resolve(draftPath);
const chapterId = basename(draft, ".archify.md");
const out = join(dirname(draft), `${chapterId}.diagrams`);
const { document } = parseExplainer(readFileSync(draft, "utf8"), { inputPath: draft });

// Exports from an earlier draft would outlive their diagrams, so start clean.
rmSync(out, { recursive: true, force: true });
let count = 0;
for (const panel of document.panels || []) {
  for (const block of panel.blocks || []) {
    if (!block.diagramType) continue;
    // An inline diagram carries its compiled spec; an @diagram names a spec file beside the draft.
    const spec = block.spec || (block.source && JSON.parse(readFileSync(join(dirname(draft), block.source), "utf8")));
    if (!spec) { console.error(`EXPORT-spec: no spec for diagram "${block.id}" in panel ${panel.id}`); process.exit(1); }
    // `meta-summary check` requires an id on every diagram (DIAGRAM-id); exports are named by it.
    if (!block.id) { console.error(`DIAGRAM-id: a diagram in panel ${panel.id} has no id; run meta-summary check first`); process.exit(1); }
    const id = block.id;
    mkdirSync(out, { recursive: true });
    const specPath = join(out, `${id}.${block.diagramType}.json`);
    writeFileSync(specPath, JSON.stringify(spec, null, 2) + "\n");
    const r = spawnSync(process.execPath,
      [join(root, "bin", "archify.mjs"), "export-svg", block.diagramType, specPath, join(out, id), "--theme", "both", "--json"],
      { encoding: "utf8" });
    if (r.status !== 0) { console.error(`EXPORT-failed: archify export-svg refused "${id}"\n${r.stdout}${r.stderr}`); process.exit(1); }
    console.log(`${panel.id}  ${id}  ${block.diagramType}  -> ${id}-light.svg, ${id}-dark.svg`);
    count++;
  }
}
console.log(`${count} diagram(s) exported to ${out}`);

#!/usr/bin/env node
// Overlay the S1–S9 integration scenario on .ua/domain-graph.json.
//
// /understand-domain groups flows by lab, but the scenario steps
// (wiki/course/hermes-integration.md) cut across labs. Nothing here is mapped
// by hand. Each flow's steps are derived through links the repo already keeps:
//
//   flow --step filePath--> lab folder --lesson map lab:--> lessons
//        --mission callout--> S-steps
//
// Article II.2 of CLAUDE.md requires every lesson's mission callout to name its
// steps, so the callout is the source of truth. Where several lessons share a
// lab (lab 07 serves 0008–0011), its flows get the union of their steps.
//
// The script writes:
//   - flow tags "S1".."S9" (old S-tags are removed first, so reruns are safe)
//   - flow domainMeta.scenarioSteps and domainMeta.scenarioLessons
//   - a nine-stop tour, S1 to S9, if the tour is empty or was written by
//     this script. A tour from anywhere else is left alone, with a warning.
//
// Run it after every /understand-domain, which rewrites the file.
//
// Usage: node tools/ua-scenario-overlay.mjs [repo-root]
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(process.argv[2] ?? ".");
const uaDir = fs.existsSync(path.join(root, ".understand-anything"))
  ? path.join(root, ".understand-anything")
  : path.join(root, ".ua");
const graphPath = path.join(uaDir, "domain-graph.json");
const graph = JSON.parse(fs.readFileSync(graphPath, "utf8"));

const STEP_RE = /\bS([1-9])\b/g;
const TOUR_TITLE_RE = /^S[1-9] · /;
const sortSteps = (a, b) => Number(a.slice(1)) - Number(b.slice(1));

function frontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  const out = {};
  if (!m) return out;
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z_]+):\s*(.*)$/);
    if (kv) out[kv[1]] = kv[2].replace(/^["']|["']$/g, "").trim();
  }
  return out;
}

// --------------------------------------------- lesson -> S-steps (callouts)

// The callout is `<div class="callout mission"> … </div>` with no nested divs.
function missionSteps(htmlPath) {
  const html = fs.readFileSync(htmlPath, "utf8");
  const m = html.match(/<div class="callout mission">([\s\S]*?)<\/div>/);
  if (!m) return null;
  return [...new Set([...m[1].matchAll(STEP_RE)].map((s) => `S${s[1]}`))];
}

// ------------------------------------------- lab folder -> lessons, S-steps

const labs = new Map(); // "07-tool-loop" -> { lessons: Set, steps: Set }
const report = { noCallout: [], noSteps: [] };
const mapsDir = path.join(root, "wiki", "lessons");

for (const file of fs.readdirSync(mapsDir).filter((f) => f.endsWith(".md"))) {
  const fm = frontmatter(fs.readFileSync(path.join(mapsDir, file), "utf8"));
  // A map with no lab writes a placeholder (lesson 0006b has "lab: —").
  if (!fm.lab?.startsWith("hermes-sdk-lab/") || !fm.material) continue;
  const folder = fm.lab.split("\\").join("/").replace(/\/$/, "").split("/")[1];
  const steps = missionSteps(path.join(root, fm.material));
  if (steps === null) { report.noCallout.push(fm.material); continue; }
  if (steps.length === 0) report.noSteps.push(fm.material);
  if (!labs.has(folder)) labs.set(folder, { lessons: new Set(), steps: new Set() });
  labs.get(folder).lessons.add(fm.lesson);
  for (const s of steps) labs.get(folder).steps.add(s);
}

// ---------------------------------------------------- flow -> lab folders

const nodes = new Map(graph.nodes.map((n) => [n.id, n]));
const flowFolders = new Map(); // flow id -> Set of lab folders
for (const e of graph.edges) {
  if (e.type !== "flow_step") continue;
  const fp = nodes.get(e.target)?.filePath?.split("\\").join("/");
  const m = fp?.match(/^hermes-sdk-lab\/([^/]+)\//);
  if (!m) continue;
  if (!flowFolders.has(e.source)) flowFolders.set(e.source, new Set());
  flowFolders.get(e.source).add(m[1]);
}

// ------------------------------------------------------- tag the flows

const flows = graph.nodes.filter((n) => n.type === "flow");
const stepFlows = new Map(); // "S6" -> [flow ids]
const untagged = [];

for (const flow of flows) {
  const steps = new Set();
  const lessons = new Set();
  for (const folder of flowFolders.get(flow.id) ?? []) {
    const lab = labs.get(folder);
    if (!lab) continue;
    lab.steps.forEach((s) => steps.add(s));
    lab.lessons.forEach((l) => lessons.add(l));
  }
  const sorted = [...steps].sort(sortSteps);
  flow.tags = [...(flow.tags ?? []).filter((t) => !/^S[1-9]$/.test(t)), ...sorted];
  flow.domainMeta = { ...(flow.domainMeta ?? {}), scenarioSteps: sorted, scenarioLessons: [...lessons].sort() };
  if (sorted.length === 0) untagged.push(flow.name);
  for (const s of sorted) {
    if (!stepFlows.has(s)) stepFlows.set(s, []);
    stepFlows.get(s).push(flow.id);
  }
}

// ------------------------------------------- tour: one stop per S-step

// Bullets read `- **S1 · Envelope.** The Job Envelope … *Built by: …*`.
const scenario = fs.readFileSync(path.join(root, "wiki", "course", "hermes-integration.md"), "utf8");
const stepText = new Map();
for (const m of scenario.matchAll(/^- \*\*(S[1-9]) · ([^*]+?)\.\*\* (.+)$/gm)) {
  const description = m[3].replace(/\s*\*Built by:[^*]*\*\s*$/, "").replace(/\*\*/g, "").trim();
  stepText.set(m[1], { title: m[2].trim(), description });
}

const tour = graph.tour ?? [];
const ownTour = tour.every((t) => TOUR_TITLE_RE.test(t.title ?? ""));
let tourNote;
if (ownTour) {
  graph.tour = [...stepText.keys()].sort(sortSteps).map((s, i) => ({
    order: i + 1,
    title: `${s} · ${stepText.get(s).title}`,
    description: stepText.get(s).description,
    nodeIds: stepFlows.get(s) ?? [],
  }));
  tourNote = `tour: ${graph.tour.length} stops`;
} else {
  tourNote = "tour: left unchanged (it was not written by this script)";
}

fs.writeFileSync(graphPath, JSON.stringify(graph, null, 2));

// ------------------------------------------------------------- report

const missingSteps = [...stepText.keys()].filter((s) => !stepFlows.has(s));
console.log(`overlay: tagged ${flows.length - untagged.length} of ${flows.length} flows; ${tourNote}`);
for (const s of [...stepFlows.keys()].sort(sortSteps)) {
  console.log(`  ${s}  ${String(stepFlows.get(s).length).padStart(2)} flows`);
}
if (stepText.size !== 9) console.log(`  warning: found ${stepText.size} of 9 step bullets in hermes-integration.md`);
for (const s of missingSteps) console.log(`  warning: ${s} has no flow`);
for (const f of untagged) console.log(`  warning: flow without a step: ${f}`);
for (const f of report.noCallout) console.log(`  warning: no mission callout in ${f}`);
for (const f of report.noSteps) console.log(`  warning: mission callout names no step in ${f}`);

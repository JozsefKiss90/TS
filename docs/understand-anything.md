# Building the course knowledge graph with Understand Anything

How to build one merged knowledge graph of the course, covering the wiki, the lessons and the lab, with the Understand Anything plugin.

## How the work is split

Each source goes through exactly one analyzer, so nothing enters the graph twice.

| Source | Analyzer | Why |
|---|---|---|
| `wiki/` (terms, lesson maps, course docs) | `/understand-knowledge` | Reads `[[wikilinks]]` and groups notes by the sections of `wiki/index.md` |
| `lessons/*.html`, `hermes-sdk-lab/`, `docs/adr/`, root governing files | `/understand` | Builds a file graph with layers and a tour |

`.ua/.understandignore` keeps `wiki/` and generated lab output (`runs/`, `traces/`, `artifacts/`) out of the root run. Read that file for the full list.

## Before every run

1. Commit your work. The graph records the commit it was built from and uses it to detect staleness.
2. Check that the wiki index is current:

   ```
   node tools/build-wiki-index.mjs --check
   ```

   If it reports stale, run `node tools/build-wiki-index.mjs` and commit `wiki/index.md`.

## Steps

### 1. Build the wiki graph

```
/understand-knowledge wiki
```

Output: `wiki/.ua/knowledge-graph.json`. Expect about 10–15 analysis agents, 3 at a time. The dashboard opens when the run finishes.

Check in the dashboard:

- Six layers: Course governance and Phases 0–4.
- The tour runs from governance through Phase 4.

Five links in existing notes do not resolve in the plugin's parser. Four use a `#heading` anchor, and one is an aliased link inside a table. Obsidian resolves them. They are missing from the graph.

### 2. Hand the wiki graph to the root run

```
cp wiki/.ua/knowledge-graph.json .ua/wiki-knowledge-graph.json
```

The root run only merges files named `*knowledge-graph*.json` in `.ua/`.

### 3. Build the root graph and merge

```
/understand
```

The run merges the wiki graph first, then analyzes the lessons, the lab and the ADRs. It pauses once to confirm `.ua/.understandignore`. Confirm it unchanged unless you want to add `docs/hermes_os/`.

### 4. Bridge the wiki half to the lessons and the lab

```
node tools/ua-bridge-wiki.mjs
```

The merge alone adds no edges between the two halves. Wiki node IDs are relative to `wiki/` (`article:lessons/<map>`), while root node IDs use repo paths (`file:lessons/<lesson>.html`). The script reads each lesson map's `material:` and `lab:` frontmatter and adds two edges per map:

| Edge | From | To |
|---|---|---|
| `documents` | `article:lessons/<map>` | `file:<material>`, the lesson page |
| `related` | `article:lessons/<map>` | `document:<lab>/README.md`, the lab module |

The lab README already links to the module's code, so every lab `.ts` file is two hops from its lesson map. The script adds an edge only when both nodes exist, and it is idempotent. Run it after every `/understand`, because a rebuild drops the added edges.

Measured on the first build (2026-10-31):

- 54 edges added. The only unresolved map is lesson 0006b, which has no lab.
- 209 of 212 tracked lab files have a graph node. The other three are `.gitignore` files and the lockfile, which the plugin skips by default.
- Every lesson map with a lab reaches all of its lab's `.ts` files within two hops.

### 5. Check the dashboard

Open it with `/understand-dashboard`. Follow a path from a term note to its lesson map, then to the lesson page and the lab code.

### 6. Build the domain graph and overlay S1–S9

```
/understand-domain
node tools/ua-scenario-overlay.mjs
```

`/understand-domain` writes `.ua/domain-graph.json` from the merged graph, so it scans no source files. It groups flows by lab. The integration scenario steps S1–S9 cut across labs, so the domain graph alone never mentions them.

The overlay adds the steps without a hand-made mapping. It follows links the repo already keeps:

| Link | Source |
|---|---|
| Flow to lab folder | The `filePath` of the flow's steps |
| Lab folder to lessons | The `lab:` field of each lesson map |
| Lesson to S-steps | The lesson's mission callout, which Article II.2 requires to name its steps |

It writes S-tags and `domainMeta.scenarioSteps` on each flow, and replaces the empty tour with nine stops, S1 to S9. Each stop takes its text from `wiki/course/hermes-integration.md`. A shared lab gives its flows the union of its lessons' steps: lab 07 serves lessons 0008–0011, so its flows carry S5, S6 and S7. Search the dashboard for `S6` to see every flow behind budget enforcement.

The script is idempotent. Run it after every `/understand-domain`, which rewrites the file.

Measured on the first build (2026-10-31): 27 of 27 flows tagged, every step has at least one flow, and the plugin's `validateGraph` passes with no issues.

## Optional, after the merge

| Command | Result | Note |
|---|---|---|
| `/understand-onboard` | One written guide built from the merged graph | Run `node tools/lesson-lint.mjs <file>` before you save it under `wiki/` |
| `/understand-chat <question>` | Answers grounded in the graph | For study sessions |
| `/understand-explain <path>` | A deep dive into one file | For example, one lab module |

## Refreshing after new lessons

1. Run `node tools/build-wiki-index.mjs` and commit.
2. Repeat steps 1–4 and step 6. `/understand` updates only what changed since the recorded commit.

## Clearing the "may be stale" banner

The dashboard shows a banner with no close button whenever a graph's recorded commit differs from HEAD and any file changed. It also counts uncommitted and untracked files. It does not apply `.understandignore`, so a commit to `tools/` raises it although the graph is still accurate.

```
node tools/ua-restamp.mjs
```

The script filters the changed files through the plugin's own ignore rules. If none is in scope, it sets the recorded commit to HEAD in `knowledge-graph.json`, `domain-graph.json` and `meta.json`. If any is in scope, it writes nothing, lists those files, and exits 1. Refresh the graphs then.

Commit first. Uncommitted files keep the banner up even after a restamp.

## What git tracks

`.gitignore` ignores everything in `.ua/` except `.understandignore`, and all of `wiki/.ua/`. The graphs are rebuilt, never committed.

---
name: meta-summary
description: Build, rebuild, or check a meta-lesson summary — one topic collected across shipped lessons, labs and ADRs into Archify chapter pages and a hub with contents, glossary and a graph navigator. Use when the user asks to summarise, review, recap, map, or visualise a topic across lessons or phases ("summarise graph orchestration across phase 3", "a summary of the trace", "rebuild the LangGraph summary"), or when `meta-summary stale` lists a summary to rebuild.
---

A summary collects what shipped lessons already teach about one topic. It never teaches anything new.
Every rule a summary must meet lives in `tools/meta-summary.mjs`, and this skill holds the order of
work only. When the tool and this file disagree, the tool wins: fix this file.

Spec: `.scratch/meta-lesson-summaries/spec.md`.

## Pinned versions

- **Archify:** the version in `PINNED_ARCHIFY` in `export-diagrams.mjs` (3.3.5 when this was written), at
  `~/.claude/skills/archify`. The helper refuses any other version with `ARCHIFY-version`. On a new
  version, re-run this procedure on one chapter, then update `PINNED_ARCHIFY`.
- **Graphify:** whatever built `graphify-out/graph.json` (its `graph.graphify_version`). This skill never
  rebuilds or updates the graph.

## Step 1: load the rules

Read before writing any chapter prose:

1. `docs/style/ste-profile.md`: the term gate, sentence rules and budgets.
2. `wiki/GLOSSARY.md`, then list `wiki/terms/`: the only terms a summary may bold or define.
3. `~/.claude/skills/archify/references/explainer-authoring.md`: the draft language.
4. `CLAUDE.md` Article III.9: the status labels.

## Step 2: turn the topic into a request

Write `summaries/<slug>/request.json`:

```json
{ "slug": "graph-orchestration", "topic": "Graph orchestration", "phases": [3], "panels": 12,
  "seeds": ["<exact graph node id>"], "queries": ["<each graphify query you ran>"], "range": ["0017", "0021"] }
```

`panels` is a target from 5 to 30, and the tool picks the grouping closest to it. `range` is optional.

## Step 3: find seeds in the graph

1. Discovery: run scoped `graphify query "<topic words>"` to learn the vocabulary. Treat the results as
   leads, never as evidence.
2. Structure: run seeded queries (`--seed <id> --depth 1`) on the nodes that carry the topic.
3. Put exact node ids in `seeds`, and record every query in `queries`.

Do not run anything that rebuilds or updates the graph. An `INFERRED` edge is a guess from proximity:
never cite it, and never let it decide content. The planner ignores inferred edges already.

## Step 4: plan

```bash
node tools/meta-summary.mjs plan summaries/<slug>/request.json --out summaries/<slug>/plan.json
```

A refusal names its rule. `SEED-none` and `PANELS-range` mean the seeds need changing. `GRAPH-stale` is
a warning: report it to the user, and do not rebuild the graph to clear it. When a shipped lesson in
scope appears in no panel's `sources`, seed one of its graph nodes and plan again.

## Step 5: write one draft per chapter

For each plan chapter, write `summaries/<slug>/chapters/<chapter.id>.archify.md`:

- **Title and conclusion.** The title line is `# <chapter title> {#<chapter.id>}`. The conclusion paragraph
  follows it, then at most four one-line reasons as a flat list. Then come `@answer scope="..."`,
  `@meta locale=en repo_url=<the repository's https URL> repo_revision=<commit>`, and every `@source`
  line, before the first `##`. Archify refuses `repo_revision` without `repo_url`. Use the plan's
  `graph.builtAtCommit` as the commit when the cited files are unchanged since then; check with
  `git diff --stat <commit> HEAD -- <paths>`.
- **Sources.** Declare one `@source` per cited range, with `path=` and `lines=start:end`. Read every range
  with `git show <commit>:<path> | sed -n 'start,endp'` before citing it.
- **Panels.** Write one `## <question> {#<panel.id>}` per plan panel, in plan order, using the plan's ids.
  The heading text is yours to write.
- **Citations.** A panel cites only paths in its own `sources`. The conclusion may cite any of the
  chapter's sources.
- **Links.** Link only to `source:`, `#<id>` in the same page, `node:` or `route:` targets. Archify refuses
  relative links, and the hub holds every link between panels.
- **Diagrams.** Give every diagram an `id=`. Use at most four native diagrams per chapter. `diagram: true` marks a panel whose nodes
  share an edge; draw one there when the cited source shows that structure, and skip it otherwise.
  Draw what the source shows, never what a graph edge only suggests.
- **Prose.** Bold only terms registered in `wiki/terms/`. Put every code identifier in backticks. Coin
  nothing. A missing term is the user's decision: name it in the report. Never register one from here.
- **Status labels.** The labels from Article III.9 appear once, in one table at the end of the last panel
  of the last chapter. The table covers the whole summary, and each row names its lesson or lab. Avoid
  the label words everywhere else, even in their ordinary sense. A word inside a code span does not count.

## Step 6: check, then finalize

```bash
node tools/meta-summary.mjs check summaries/<slug>/plan.json summaries/<slug>/chapters
node ~/.claude/skills/archify/bin/archify.mjs finalize explainer \
  summaries/<slug>/chapters/<chapter.id>.archify.md summaries/<slug>/chapters/<chapter.id>.html \
  --repo-root . --json
```

Repeat `check` until it reports 0 errors. Fix the draft, never the plan or the registry. Then finalize
every chapter, and fix the draft until each receipt says `pass`. Archify's writing warnings are advice;
the tool's findings are not.

## Step 7: export diagrams, then build the hub

```bash
node .claude/skills/meta-summary/export-diagrams.mjs ~/.claude/skills/archify summaries/<slug>/chapters/<chapter.id>.archify.md
node tools/meta-summary.mjs hub summaries/<slug>/plan.json summaries/<slug>/chapters --out summaries/<slug>
```

`hub` checks everything again, plus receipts and exports. It writes nothing on a failure. All chapters
must pin the same `repo_revision`.

`export-svg` can refuse a layout that `finalize` accepted, with routes outside the frame or overlapping
edges. Reorder the diagram's nodes or simplify it, then finalize that chapter again before exporting.

## Step 8: report

State:

- the panel and chapter count, and the path to `summaries/<slug>/index.html`;
- which checks ran: `check`, each `finalize` receipt, and `hub`;
- that `finalize` does not run a browser, and that no visual review was done, unless one was;
- any `GRAPH-stale` warning, and any unregistered term you left out.

Do not claim a check that did not run.

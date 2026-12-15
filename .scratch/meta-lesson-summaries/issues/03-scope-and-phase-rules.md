# 03: Scope and phase rules

**What to build:** The planner and the check enforce what a summary may cover. A node is in scope only when its source is a shipped lesson in a requested phase, that lesson's lab, or an ADR that the lesson or lab cites. The roadmap's status column decides what counts as shipped. An optional lesson range narrows the scope. A summary can span several phases. Each chapter belongs to exactly one phase. Chapters are ordered by phase, then by earliest lesson. Inside a phase, graph communities and relationships decide the grouping, not lesson boundaries. The hub shows a marker where the summary crosses into the next phase. The requested panel count, 5 to 30 with a default of 12, is spread across chapters with at least one panel each. A chapter needing more than four diagrams is split.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 02

**Status:** done

- [x] Nodes from unshipped lessons and from phases not requested are excluded from the plan
- [x] A lesson range keeps only nodes inside it
- [x] No chapter in any plan draws on more than one phase; the hub shows phase markers
- [x] A panel count outside 5–30, or too small to give each chapter a panel, is refused with a named error (the count is now a target; see the decision below)
- [x] Seeds that resolve to no in-scope node are refused with a named error
- [x] The same request and graph hash produce a byte-identical plan
- [x] Panel ids survive a graph change that does not touch the panel's nodes
- [x] The tool warns when the graph's built-at commit differs from the current commit
- [x] `check` refuses a chapter citing sources from two phases
- [x] `check` refuses a source line range that does not exist at the pinned revision
- [x] `check` refuses a draft whose panel count differs from the plan

## Comments

**2026-12-15, carried over from the review of ticket 02.**
- **Panel grouping.** `plan` cuts a sorted node list into contiguous slices. Adding one node moves the slice boundaries and changes the ids of other panels. The criterion "panel ids survive a graph change that does not touch the panel's nodes" needs grouping by something stable, such as community, then source file.
- **Current commit.** The plan does not yet record the current commit. Add it with the stale-graph warning.
- **Lessons through labs.** `lessonsCovered` counts only `lessons/` sources. A panel built from lab files must count the lessons that the roadmap ties to that lab, or ticket 06's staleness mode cannot see it.
- **Real-graph observation.** Seeding `admitWorkflowGraph` in Phase 3 pulls in `formatIssues()` from lab 07 (Phase 1) and many test files.

**2026-12-15, implementation.**
- **Scope** comes from the roadmap. A lesson is in scope when it is ✅, in a requested phase, and inside the optional range. A lab is in scope when such a lesson lists it. The lab belongs to the phase of the earliest shipped lesson that lists it, so no source belongs to two phases. An ADR is in scope when an in-scope node's label names it and `docs/adr/NNNN-*.md` exists. The plan records `scope: { lessons, labs }` with each phase.
- **Grouping.** Panels are shared across phases, then across graph communities inside a phase, by the D'Hondt method. A community with several panels is cut in source-file order. A community keeps its panel ids while its own nodes and its share of the panels are unchanged.
- **Diagrams.** A panel needs a diagram when two of its nodes share an extracted edge. A phase's chapter splits after four such panels (`<slug>-phase-N`, then `-2`, `-3`).
- **Panel count.** The planner makes at most one panel per selected node, so a small topic can get fewer panels than requested.
- **Check rules added:** `SCOPE-phase`, `SOURCE-lines`, `SOURCE-revision` and `PANEL-count`. Line ranges are read with `git show <rev>:<path>` in `--repo`.
- **Hub:** one contents section per phase with a `phase-marker` heading. `lessonsCovered` is every in-scope shipped lesson, so the staleness mode in ticket 06 sees lessons reached only through labs.
- **Real graph:** a Phase 3 `admitWorkflowGraph` plan no longer reaches lab 07. Lab test files stay in scope, because they are part of the lab.

**2026-12-15, review fixes.**
- **Below five panels.** A plan whose seeds reach fewer than 5 in-scope nodes is refused with `PANELS-range`. The old token-seed fixture (2 nodes) now tests that refusal.
- **ADRs cited in text.** A panel may cite an ADR that one of its source files names in its text, as well as one a node's label names.
- **One fault, one finding.** A wrong heading count gives `PANEL-count` alone, naming the missing and unknown ids. `PANEL-missing` and `PANEL-unknown` remain for a right count with a wrong id.
- **Standards:** one `git` helper, one `linksInto` helper, and the header names the `git` requirement. The roadmap parser stays local. `tools/build-wiki-index.mjs` parses the same headings with another regex. Sharing it is a separate refactor.
- **Open: panel-id stability.** The review showed the criterion is only partly met. With a fixed panel count, adding nodes to community B can take a panel from community A, and A's panels then get new ids. More communities than panels, and a split at four diagrams, can also renumber untouched panels. The test passes because its case moves no panel between communities. Meeting the criterion in full needs a decision. Either panels get a size, not a count, or the guarantee is restated as "ids survive while the panel's community and its share of panels are unchanged".

**2026-12-15, decision: panels are graph units (user chose option 2).**
- A panel is a whole unit of the graph: one node, one community's nodes from one source file, or one community. Panels are never cut by count or merged. The plan records the chosen level as `grouping`.
- The requested count is a target. The planner picks the grouping whose total is closest to it within 5 to 30, and a tie goes to the finer grouping. If no grouping fits, `PANELS-range` is refused.
- Panel ids come from the phase's base chapter id, so a split at four diagrams never renumbers a panel.
- Tests:
  - the review's case, where one community grows, now keeps every other panel id;
  - a split chapter's panels keep the phase id;
  - the grouping closest to the target is chosen.
- Real graph:
  - the admission topic, target 6, gets 5 panels at `community` grouping;
  - the trace topic, target 12, gets 10 panels at `node` grouping.
- The spec's plan rules are amended to match.

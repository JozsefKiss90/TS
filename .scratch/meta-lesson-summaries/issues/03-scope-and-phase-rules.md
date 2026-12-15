# 03: Scope and phase rules

**What to build:** The planner and the check enforce what a summary may cover. A node is in scope only when its source is a shipped lesson in a requested phase, that lesson's lab, or an ADR that the lesson or lab cites. The roadmap's status column decides what counts as shipped. An optional lesson range narrows the scope. A summary can span several phases. Each chapter belongs to exactly one phase. Chapters are ordered by phase, then by earliest lesson. Inside a phase, graph communities and relationships decide the grouping, not lesson boundaries. The hub shows a marker where the summary crosses into the next phase. The requested panel count, 5 to 30 with a default of 12, is spread across chapters with at least one panel each. A chapter needing more than four diagrams is split.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 02

**Status:** ready-for-agent

- [ ] Nodes from unshipped lessons and from phases not requested are excluded from the plan
- [ ] A lesson range keeps only nodes inside it
- [ ] No chapter in any plan draws on more than one phase; the hub shows phase markers
- [ ] A panel count outside 5–30, or too small to give each chapter a panel, is refused with a named error
- [ ] Seeds that resolve to no in-scope node are refused with a named error
- [ ] The same request and graph hash produce a byte-identical plan
- [ ] Panel ids survive a graph change that does not touch the panel's nodes
- [ ] The tool warns when the graph's built-at commit differs from the current commit
- [ ] `check` refuses a chapter citing sources from two phases
- [ ] `check` refuses a source line range that does not exist at the pinned revision
- [ ] `check` refuses a draft whose panel count differs from the plan

## Comments

**2026-12-15, carried over from the review of ticket 02.**
- **Panel grouping.** `plan` cuts a sorted node list into contiguous slices. Adding one node moves the slice boundaries and changes the ids of other panels. The criterion "panel ids survive a graph change that does not touch the panel's nodes" needs grouping by something stable, such as community, then source file.
- **Current commit.** The plan does not yet record the current commit. Add it with the stale-graph warning.
- **Lessons through labs.** `lessonsCovered` counts only `lessons/` sources. A panel built from lab files must count the lessons that the roadmap ties to that lab, or ticket 06's staleness mode cannot see it.
- **Real-graph observation.** Seeding `admitWorkflowGraph` in Phase 3 pulls in `formatIssues()` from lab 07 (Phase 1) and many test files.

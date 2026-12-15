# 02: Thin path, one chapter from request to hub

**What to build:** The summary tool exists and runs end to end for the simplest case. Given a summary request and a graph snapshot, `plan` writes a plan with one chapter in one phase. The plan lists panels, the graph nodes each panel covers, and the sources each panel may cite. `check` takes the plan and a chapter draft and refuses any `@source` the plan does not allow for that panel. `hub` takes the checked plan and a finalised chapter with its Archify receipt. It writes a standalone hub page with the conclusion and a table of contents, plus the summary manifest. Without a passing receipt, `hub` writes nothing.

The request and manifest shapes are those in the spec. The tool reads the graph only and never rebuilds it. It has no dependencies, like the lesson linter.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] A small fixture graph in Graphify's node-link format, with a fixture roadmap beside it, is checked in for tests
- [ ] `plan` resolves seeds (exact node ids or vocabulary tokens) and writes a plan with one chapter
- [ ] The plan records the graph's built-at commit, the graph hash and the queries used
- [ ] `check` passes a draft whose sources are all allowed, and fails with a named rule id on one that is not
- [ ] `hub` writes an offline hub page with the conclusion and a table of contents linking to the chapter's panels
- [ ] `hub` writes a manifest matching the spec's shape, including `lessonsCovered`
- [ ] `hub` refuses to build when the finalize receipt is missing or not passing, and writes nothing
- [ ] Tests drive only the three commands, and assert on their outputs and exit codes

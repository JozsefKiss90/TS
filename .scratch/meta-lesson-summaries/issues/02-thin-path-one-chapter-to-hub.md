# 02: Thin path, one chapter from request to hub

**What to build:** The summary tool exists and runs end to end for the simplest case. Given a summary request and a graph snapshot, `plan` writes a plan with one chapter in one phase. The plan lists panels, the graph nodes each panel covers, and the sources each panel may cite. `check` takes the plan and a chapter draft and refuses any `@source` the plan does not allow for that panel. `hub` takes the checked plan and a finalised chapter with its Archify receipt. It writes a standalone hub page with the conclusion and a table of contents, plus the summary manifest. Without a passing receipt, `hub` writes nothing.

The request and manifest shapes are those in the spec. The tool reads the graph only and never rebuilds it. It has no dependencies, like the lesson linter.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** None (can start immediately)

**Status:** done

- [x] A small fixture graph in Graphify's node-link format, with a fixture roadmap beside it, is checked in for tests
- [x] `plan` resolves seeds (exact node ids or vocabulary tokens) and writes a plan with one chapter
- [x] The plan records the graph's built-at commit, the graph hash and the queries used
- [x] `check` passes a draft whose sources are all allowed, and fails with a named rule id on one that is not
- [x] `hub` writes an offline hub page with the conclusion and a table of contents linking to the chapter's panels
- [x] `hub` writes a manifest matching the spec's shape, including `lessonsCovered`
- [x] `hub` refuses to build when the finalize receipt is missing or not passing, and writes nothing
- [x] Tests drive only the three commands, and assert on their outputs and exit codes

## Comments

**2026-12-15, implementation.** The plan lists each chapter's draft file as `<chapter-id>.archify.md`. Each panel's `## … {#id}` anchor must equal its plan panel id, and Archify keeps that id as the HTML anchor. Seeds are exact node ids or whole-word label tokens. The planner adds neighbours over EXTRACTED edges only. The request may carry `queries` (the Graphify commands the agent ran), and the plan records them. `check` maps each `[](source:id)`, `source:id` row cell and `source=id` argument to its panel. Rules so far: `SCOPE-source`, `SOURCE-undeclared`, `DRAFT-missing`. `hub` reads each chapter's draft, page and `.finalize-summary.json`. It refuses unless the receipt passes and its sha256 matches the page bytes, and it validates all chapters before writing. 10 tests here, 34 across `tools/test/`. A mutation that removes the byte check fails 2 tests.

Seen on the real graph, for ticket 03: seeding `admitWorkflowGraph` in Phase 3 pulls in `formatIssues()` from lab 07 (Phase 1) and many test files. The scope rules must filter both by phase.

**2026-12-15, review fixes.** A two-axis review found these problems:
- A seed that matched nothing crashed the planner.
- `@diagram … source=` and `source=` inside code fences were read as citations.
- Nothing enforced the panel headings.
- `hub` neither re-checked the draft nor tied the receipt to the draft's bytes.
- `localeCompare` made the plan's sort order depend on the locale.
- The draft was parsed twice, and the second parser copied the library's argument reader.

Fixed test-first. The new rules are `SEED-none`, `PANEL-missing`, `PANEL-unknown`, `RECEIPT-missing`, `RECEIPT-failing`, `RECEIPT-page`, `RECEIPT-draft` and `PAGE-missing`. `hub` now runs the same checks as `check`, and refuses unless the receipt's `specification.sha256` matches the draft. Every finding carries `sev`. `directiveArg` in the shared library now also reads bare `key=value`. Lesson and wiki lint output is still byte-identical. 40 tests pass across `tools/test/`.

Deferred to ticket 03, which owns them: stable panel grouping, recording the current commit, and lesson coverage through labs.

# 07: The skill, proven on LangGraph

**What to build:** A repo-local meta-summary skill, beside the lesson-authoring skill, runs the whole procedure on request:
1. Turn the learner's topic into a request.
2. Run `plan`.
3. Run scoped Graphify queries for discovery, then seeded ones for structure.
4. Write one Archify explainer draft per chapter.
5. Run `check`, then Archify `finalize explainer` for each chapter, and export the diagrams as static images.
6. Run `hub`.
7. Report the result.

The skill loads the style profile and the term registry. It uses the existing graph and never rebuilds it. It never treats inferred edges as evidence. It pins the Archify version it was verified against.

The proof is a real build: the LangGraph and graph orchestration explainer is rebuilt as the first summary, in the dedicated summaries folder. The hand-made copy in Graphify's output folder is then labelled as an example from before the new system, and not deleted.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 03, 04, 05

**Status:** ready-for-agent

- [ ] The skill's description triggers on requests for a summary across lessons
- [ ] The skill holds procedure only; every enforceable rule lives in the summary tool
- [ ] The LangGraph summary builds with `check` clean and every chapter's finalize receipt passing
- [ ] The LangGraph summary has a table of contents, glossary, navigator and between 5 and 30 panels
- [ ] Every chapter stays in one phase and cites only shipped lessons, their labs and cited ADRs
- [ ] Static diagram exports exist beside each chapter
- [ ] The hand-made explainer is labelled as an example from before the new system, and still exists
- [ ] The report states which checks ran and that no visual review was done, unless one was

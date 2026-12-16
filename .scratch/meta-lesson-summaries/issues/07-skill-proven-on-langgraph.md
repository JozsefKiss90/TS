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

**Status:** done

- [x] The skill's description triggers on requests for a summary across lessons
- [x] The skill holds procedure only; every enforceable rule lives in the summary tool
- [x] The LangGraph summary builds with `check` clean and every chapter's finalize receipt passing
- [x] The LangGraph summary has a table of contents, glossary, navigator and between 5 and 30 panels
- [x] Every chapter stays in one phase and cites only shipped lessons, their labs and cited ADRs
- [x] Static diagram exports exist beside each chapter
- [x] The hand-made explainer is labelled as an example from before the new system, and still exists
- [x] The report states which checks ran and that no visual review was done, unless one was

## Implementation (2026-12-16)

- Skill: `.claude/skills/meta-summary/SKILL.md` (procedure only) and `export-diagrams.mjs`, which parses a draft with Archify's own explainer parser and runs `archify export-svg` per diagram. Pinned to Archify 3.3.5; the helper refuses any other version. The skill loader lists the skill by its description.
- Tool: `hub` refuses a chapter diagram with no light and dark export (`EXPORT-missing`) and lists exports per chapter in the manifest. The status-label check ignores code spans. Spec amended for both.
- Proof: `summaries/langgraph-orchestration/`: 3 chapters, 11 panels, 7 diagrams with light and dark SVG, all phase 3, lessons 0017-0021, labs 12-13, ADR 0001, pinned to 47a0444. `check` 0 errors; all three finalize receipts pass (browser gate not run); `hub` exit 0; hub has 29 glossary terms and a navigator of 58 nodes and 119 extracted edges; `stale` reports 0 of 1. A fresh agent wrote the drafts by following the skill; its report drove the skill fixes. Three numbers in chapter 3 were spot-checked against the pinned sources.
- Pre-system label: `graphify-out/explainers/PRE-SYSTEM-EXAMPLE.md` (graphify-out is untracked, so the label is local only). The hand-made files are unchanged and their receipt still matches.

Found in the build:
- Archify 3.3.5 refuses relative links in a draft, so the `LINK-hub` rule from ticket 05 could never pass finalize. User decision: traversal lives in the hub only; the rule and its tests are removed and the spec amended.
- `@meta repo_revision` needs `repo_url`; `export-svg` can refuse a layout `finalize` accepts. Both are now in the skill.
- Registry aliases that are ordinary words (strict, job, gate, pack, wiring, fake, mock) put their terms in the glossary wherever the word appears. "Strict" in the drafts means a strict Zod parse, while the registry aliases it to TypeScript strict mode. Registry question for the user, not fixed here.
- No visual or browser review was done.

## Review (2026-12-16)

Fixed:
- Diagram ids: the tool and the export helper could name an id-less diagram differently. `check` now requires an id on every diagram (`DIAGRAM-id`), and the helper refuses one without.
- `check` enforces at most four diagrams per chapter (`DIAGRAM-count`) and one pinned revision across chapters (`REVISION-mixed`), so the manifest's `revision` means every source.
- Code-span stripping is one exported helper, `withoutCode`, shared by the term gate and the status-label check. Lesson and wiki lint output unchanged.
- Export helper findings carry rule ids (`ARCHIFY-version`, `EXPORT-spec`, `DIAGRAM-id`, `EXPORT-failed`) and exit 1; the Archify pin lives only in `PINNED_ARCHIFY`, and the skill points there.
- Chapter 3's status table: the "Not evaluated" row (not an Article III.9 label) is gone; the ADR decision is graded on the lab scale; rows now cover lessons 0017-0021, not only 0021. Re-checked, re-finalized (pass), re-exported, hub rebuilt.

Not changed:
- Reading order follows the plan's grouping: chapter 1 is lab code, lesson 0017 first appears in chapter 2, and chapter 3 has one panel. A plan-ordering question for later, not a broken rule.
- The diagram-type list is written in the tool and also comes from Archify's parser in the helper. A new Archify type would need adding to the tool.
- Whether a status table covers the whole summary is judged, not checked by the tool.

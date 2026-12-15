# 01: The linter checks Archify drafts

**What to build:** The lesson linter gains a draft mode. Pointed at an Archify explainer draft, it reports the same mechanical style findings it reports for a lesson: banned words, coinages, sentences over 25 words, em-dash count, and the other rules the style profile marks as mechanical. Archify directives (`@source`, `@steps`, diagram rows, code fences) are not read as prose. Both modes read one shared copy of the rule data, so a rule added for lessons applies to summaries too. This is the prefactor for the summary tool's term and style checks.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** None (can start immediately)

**Status:** done

- [x] Running the linter over all shipped lessons gives the same findings and exit code as before the change
- [x] The draft mode reports rule-id findings for prose in an Archify explainer draft
- [x] Directive lines, diagram rows and code fences in a draft produce no prose findings
- [x] Lesson mode and draft mode read the rule data from one place, with no copy
- [x] ERROR findings in a draft exit non-zero; WARN findings do not
- [x] Fixture drafts cover one clean draft and one draft per mechanical rule

## Comments

**2026-12-15, implementation.** The checks moved into a shared module that the CLI imports, so ticket 04 can import the same copy. A `--json` flag was added for tests and later callers. Drafts are recognised by the `.archify.md` extension. One addition beyond the ticket's wording: rows of `@callout`, `@prose`, `@comparison` and `@facts`, plus the title and detail cells of `@steps` rows, are linted as prose, because the reader reads them on the page. Their id, diagram and node cells are not linted. The output over all lessons and wiki notes is byte-identical to the output before the change (the lessons' existing 108 errors are unchanged). 21 tests pass with `node --test tools/test/*.test.mjs`. On the hand-made LangGraph draft, the linter reports 3 real errors: "harness" twice, and one 26-word sentence.

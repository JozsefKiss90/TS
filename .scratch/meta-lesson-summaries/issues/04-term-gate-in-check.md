# 04: Term gate in check

**What to build:** `check` enforces the course's term gate on summary prose. A word passes when it is ordinary English, a Technical Name registered in the wiki's term registry, or a literal code identifier. A term not in the registry fails, and the report names the term and the panel that used it, so the author can register it through lesson bookkeeping or remove it. A summary never registers a term itself. Banned words, coinages and sentence-level rules fail through the linter's draft mode. `check` also requires that status labels for planned or unbuilt capabilities appear only once, in one table near the end of the last chapter.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 01, 02

**Status:** done

- [x] A fixture term registry is checked in beside the fixture graph
- [x] A draft that uses an unregistered Technical Name fails, naming the term and the panel
- [x] A draft that uses only registered names, ordinary words and `<code>` identifiers passes
- [x] Banned words and coinages fail with the linter's rule ids
- [x] Status labels outside the single closing table fail with a named rule id
- [x] The tool never writes to the term registry

## Comments

**2026-12-15, implementation.**
- **How "unregistered Technical Name" is detected.** No mechanical check can tell ordinary English from jargon, so `check` uses two signals the style profile already defines:
  - **`TERM-unregistered`:** a phrase in bold claims to be a term, because bold marks a defined term at first use and nothing else. It fails unless it is a term or an alias in `wiki/terms/`.
  - **`TERM-identifier`:** a code-shaped word outside backticks fails unless it is registered. Code-shaped means camelCase, PascalCase with an inner capital, snake_case, or `name()`.
- **Product names.** TypeScript, JavaScript and GitHub pass as ordinary names. Every other product name must be registered, as LangGraph.js and OpenTelemetry already are.
- **Linter errors** from draft mode are reported by `check` under their own rule ids, with the panel that holds the line. Warnings are not.
- **`STATUS-label`:** implemented, prepared or planned may appear only in the last table of the last panel of the last chapter.
- The registry is read from `--repo`'s `wiki/terms/` and never written. A test compares its bytes before and after.
- **Linter change:** `draftBlocks` is exported and carries `raw` and `table`. Lesson and wiki lint output are byte-identical before and after.
- **Calibration on the hand-made LangGraph explainer:**
  - 1 `TERM-unregistered`: a bolded sentence;
  - 4 `TERM-identifier`: bare identifiers in the provenance table;
  - 9 `STATUS-label`: labels in prose and in a per-lesson table;
  - no false positives.
- **Not detected:** an ordinary-looking word used as jargon, with no bold and no code shape. That stays a judgement check, as TERM-2 is in the profile.

**2026-12-15, review fixes.**
- **Shared library.** The term gate (`termGate`), the label pattern (`STATUS_LABEL`) and `escapeRe` now live in `tools/lib/prose-lint.mjs`, as the library header requires. `lesson-lint` can adopt them later. The lint output for lessons and wiki is byte-identical.
- **Rule ids follow the profile.** `TERM-1` covers a bold phrase that is not a term and a code-shaped word. `PARA-6` covers a status label outside the closing table.
- **Plan titles pass the gate.** The plan puts code-shaped words in suggested panel titles in backticks, for example `` `admitWorkflowGraph()` ``. Drafts can use the titles as headings. The test helper does so again.
- **Fixed gate errors:**
  - bold inside a code span is treated as code;
  - a registered term in the plural passes;
  - a code-shaped alias matches only its exact spelling, so `workflowGraph` no longer passes because `WorkflowGraph` is an alias.
- **Hermes OS labels.** accepted, scaffolded, proposed clarification, open decision and illustrative only now count as status labels, as Article III.9 lists them. TERM-3 gives each word one meaning, so any use counts as a label. That includes "the team prepared the data".
- **Tests.** The banned-word and coinage tests now assert exactly one finding each. The fixture term notes carry the full `wiki/GLOSSARY.md` schema, and LangGraph.js is registered, as it is in the real wiki.
- **Calibration after the fixes, on the LangGraph explainer:**
  - 5 `TERM-1`;
  - 12 `PARA-6`. Three of these are "the accepted move" (lines 71, 136 and 180), which uses "accepted" for a graph move rather than an ADR status. That is a TERM-3 collision in the course's own vocabulary.
- **Not done:** the values in the closing table are not checked, so a value such as "done" passes.

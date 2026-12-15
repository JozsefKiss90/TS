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

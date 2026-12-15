# 06: Staleness mode and lesson bookkeeping

**What to build:** The summary tool gains a staleness mode. It reads every summary manifest and the roadmap. It lists a summary as stale when one of its phases gained a shipped lesson not in `lessonsCovered`, or when its graph commit is older than the latest graph build. It lists only and never rebuilds. The lesson-authoring skill gains one bookkeeping step: after a lesson ships, run the staleness mode and record any stale summaries in the dated notes update. The rest of lesson authoring is unchanged.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 02

**Status:** done

- [x] A newly shipped lesson in a covered phase marks the summary stale
- [x] A newly shipped lesson in another phase does not
- [x] A graph rebuilt after the summary's graph commit marks it stale
- [x] With no summaries present, the mode reports nothing and exits zero
- [x] The mode writes no files
- [x] The lesson-authoring skill's bookkeeping lists the staleness step, and nothing else in it changes

## Comments

**2026-12-16, implementation.**
- **Command.** `node tools/meta-summary.mjs stale [--summaries <dir>] [--roadmap <r.md>] [--graph <g.json>] [--json]` reads `<dir>/*/manifest.json`. The default folder is `summaries/` at the repo root. The spec asks for one dedicated root folder but does not name it, and ticket 07 creates it.
- **Stale by lesson.** A shipped (✅) lesson in one of the summary's phases is missing from `lessonsCovered`.
- **Stale by graph.** The current graph's `built_at_commit` differs from the manifest's.
- **Output and exit.** The mode prints one `STALE <slug>: …` line per summary, or JSON with `--json`. It always exits 0, because a stale summary is information, not a failure.
- **Lesson ranges.** A summary planned over a lesson range would always look stale, since lessons outside the range are never covered. The plan's `scope.range` and the manifest's `range` now record the range, and only lessons inside it count. A mutation test confirms this.
- **Bookkeeping.** The lesson-authoring skill's bookkeeping line gains the staleness step. Nothing else in the skill changed (a two-line insertion).
- **Real repo:** `stale` reports "0 stale of 0 summaries." and exits 0.

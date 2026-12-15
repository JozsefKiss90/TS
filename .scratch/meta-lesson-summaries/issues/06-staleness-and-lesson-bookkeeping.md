# 06: Staleness mode and lesson bookkeeping

**What to build:** The summary tool gains a staleness mode. It reads every summary manifest and the roadmap. It lists a summary as stale when one of its phases gained a shipped lesson not in `lessonsCovered`, or when its graph commit is older than the latest graph build. It lists only and never rebuilds. The lesson-authoring skill gains one bookkeeping step: after a lesson ships, run the staleness mode and record any stale summaries in the dated notes update. The rest of lesson authoring is unchanged.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 02

**Status:** ready-for-agent

- [ ] A newly shipped lesson in a covered phase marks the summary stale
- [ ] A newly shipped lesson in another phase does not
- [ ] A graph rebuilt after the summary's graph commit marks it stale
- [ ] With no summaries present, the mode reports nothing and exits zero
- [ ] The mode writes no files
- [ ] The lesson-authoring skill's bookkeeping lists the staleness step, and nothing else in it changes

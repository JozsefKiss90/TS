# 08: Constitution amendment

**What to build:** The constitution gains an Article that defines a meta-lesson summary. It names Graphify as the authority for summary structure, and Archify as the authority for rendering and delivery checks. It states the scope rule, the phase rule, the 5 to 30 panel range and the glossary rule, and says that lessons remain the primary teaching unit. Per Article VII, it states what it displaces. Summaries are exempt from the lesson anatomy and the 2,000-word lesson budget, and the panel range replaces the budget. They stay bound by the do-not-coin rule, the single status table, and the rest of the readability Article. The governing-documents table gains a row for summaries. The change is recorded as a dated update in the notes file.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 07

**Status:** done

- [x] The new Article names both tools and their roles
- [x] The new Article states the scope, phase, panel-range and glossary rules
- [x] The Article states what it displaces and what still binds summaries
- [x] The governing-documents table has a row for summaries
- [x] A dated notes update records the amendment and why it was made
- [x] No shipped lesson is edited

## Implementation (2026-12-16)

- `CLAUDE.md`: new Article IX (definition, the two tools and their roles, scope, phase, size and glossary rules, lessons as the primary unit, what it displaces, what still binds, enforcement). Governing-documents table gains a `summaries/` row. Article VIII.7 names summary drafts and hubs as course material.
- Judgement in the wording, beyond the spec: Archify's four diagrams per chapter replace the one-to-three diagram budget, and the sentence and em-dash limits apply per chapter. A summary is no evidence for learning records or glossary promotions.
- `NOTES.md`: dated update "2026-12-16 — constitution amended: Article IX". Only that block is committed; the user's uncommitted 2026-12-10 update in the same file was left unstaged.
- No shipped lesson edited: no commit on this branch touches `lessons/`, and the working tree has no change there.

## Review (2026-12-16)

Fixed:
- "Nothing is added to lessons" was false: the `stale` run after a status flip is an addition. Article I.5 now names it, and Article IX states it with the reason it cannot be cut; the NOTES update says the same. Article IX also records that cutting was considered first.
- "Archify's four diagrams per chapter" now reads "at most four".
- The `stale` description now includes a rebuilt graph, not only a newly shipped lesson.
- Enforcement no longer claims the tool checks every rule: it lists what `check` covers, says it fails on the linter's error-level findings (Article VIII.6), and says unchecked rules such as VIII.4's 100-word rule are judged and reported as judged. The skill is said to hold the pinned Archify version.
- Article IX defines its own words: panel, chapter, hub, Graphify, Archify, extracted and inferred edges, the finalize receipt.

Left for the user:
- Rules beyond the spec's text: the diagram limit, per-chapter sentence and em-dash limits, "no roadmap row" and "no evidence for learning records or promotions". Ratified by the user 2026-12-16: all five stay in Article IX.
- `docs/style/ste-profile.md` still states the 1-3 diagram budget for lessons without the summary exception; CLAUDE.md wins the conflict.

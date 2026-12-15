# 04: Term gate in check

**What to build:** `check` enforces the course's term gate on summary prose. A word passes when it is ordinary English, a Technical Name registered in the wiki's term registry, or a literal code identifier. A term not in the registry fails, and the report names the term and the panel that used it, so the author can register it through lesson bookkeeping or remove it. A summary never registers a term itself. Banned words, coinages and sentence-level rules fail through the linter's draft mode. `check` also requires that status labels for planned or unbuilt capabilities appear only once, in one table near the end of the last chapter.

Parent: `.scratch/meta-lesson-summaries/spec.md`

**Blocked by:** 01, 02

**Status:** ready-for-agent

- [ ] A fixture term registry is checked in beside the fixture graph
- [ ] A draft that uses an unregistered Technical Name fails, naming the term and the panel
- [ ] A draft that uses only registered names, ordinary words and `<code>` identifiers passes
- [ ] Banned words and coinages fail with the linter's rule ids
- [ ] Status labels outside the single closing table fail with a named rule id
- [ ] The tool never writes to the term registry

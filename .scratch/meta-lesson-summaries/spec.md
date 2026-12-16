# Spec: Meta-lesson summaries built from the Graphify graph and Archify explainers

Status: ready-for-agent

## Problem Statement

The course has 28 shipped lessons across five phases. Each lesson is strictly segmented: one main question, one lab, a 2,000-word budget. That segmentation suits learning one step. It does not suit seeing a topic whole.

A topic such as "graph orchestration", "the trace", or "evidence" is spread over many lessons, labs, ADRs and glossary notes. To review it, the learner must reopen five or more lessons and rebuild the big picture by hand. Nothing in the workspace collects a topic across lessons, and nothing shows how its parts connect.

One working example exists. A LangGraph explainer was produced by querying the Graphify knowledge graph and rendering the result with Archify. It proves the approach. But it was made by hand, in an ad-hoc folder, with no governance. Its terms are not checked against the course glossary. Its scope is not checked against the lessons it summarises. It cannot be repeated on demand, sized to a request, or reused later as material for a book. Neither Graphify nor Archify has any standing in the course's governing documents, so nothing says a summary must be built this way or what it may contain.

## Solution

A new skill, used on request, builds a **meta-lesson summary** for a chosen topic. A summary collects, distils and visualises what the shipped lessons already teach about that topic. It may cut across lessons freely, but never across a phase boundary inside a chapter, and never beyond what the lessons and their labs establish.

Graphify and Archify become the course's authoritative governance tools for summaries:

- **Graphify supplies the structure.** Graph queries over the existing graph snapshot select the nodes, relationships and sources for the topic. The query results decide which chapters exist and what each chapter covers.
- **Archify supplies the views.** Each chapter is an Archify explainer: conclusion first, panels, native diagrams, animated step walkthroughs, and source citations pinned to a commit.
- **A hub page ties them together.** It holds the table of contents, the shared glossary, and a navigator over the graph snapshot. Every node shown links to the panels that explain it, and every panel links back to its nodes. A reader can traverse the topic by chapter, by graph neighbourhood, or by glossary term.

A summary has 5 to 30 panels, chosen from the request. It has distinct chapters, a table of contents, and a glossary drawn from the course's term registry. Every summary also writes a manifest that records its chapters, panels, sources, terms and pins. A later step compiles that manifest into larger assets such as a book.

Future roadmap lessons are still authored the traditional way. When a lesson ships, its bookkeeping marks every summary whose scope includes that lesson's phase as stale, so the summary can be rebuilt on request.

## User Stories

1. As the learner, I want to ask for a summary of one topic across all shipped lessons, so that I can see the topic whole without reopening each lesson.
2. As the learner, I want to name the topic in my own words, so that I do not need to know graph node ids.
3. As the learner, I want to restrict a summary to selected phases, so that I can review only what I have reached.
4. As the learner, I want to restrict a summary to a lesson range, so that I can review a recent stretch of work.
5. As the learner, I want to ask for a size between 5 and 30 panels, so that a summary fits the time I have.
6. As the learner, I want a sensible default size when I do not ask for one, so that a plain request still works.
7. As the learner, I want the summary to open with its conclusion, so that I get the big picture first.
8. As the learner, I want distinct chapters, so that a long summary has a shape I can hold in mind.
9. As the learner, I want a table of contents, so that I can jump to any chapter or panel.
10. As the learner, I want a glossary of every term the summary uses, so that I never meet an undefined word.
11. As the learner, I want each glossary entry to use the same definition as the course's term note, so that one word carries one meaning everywhere.
12. As the learner, I want each glossary entry to link to the panels that use it, so that I can see the term in context.
13. As the learner, I want each glossary entry to name the lesson that introduced it, so that I can return to the original teaching.
14. As the learner, I want a navigator over the graph snapshot, so that I can see how the topic's parts connect.
15. As the learner, I want to click a graph node and reach the panels that explain it, so that the graph is a way in, not a picture.
16. As the learner, I want each panel to show the graph nodes it covers, so that I can move from a panel back to the graph.
17. As the learner, I want "next" and "previous" links between panels, so that I can read the summary straight through.
18. As the learner, I want links that follow graph relationships between panels, so that I can traverse the topic by connection rather than by order.
19. As the learner, I want diagrams where structure or sequence matters, so that I see a flow instead of reading about it.
20. As the learner, I want animated, stepped walkthroughs of a diagram where a process unfolds, so that I can follow one step at a time.
21. As the learner, I want charts where the lessons measured numbers, so that measured results are compared at a glance.
22. As the learner, I want every claim to link to its source in a lesson, lab file or ADR, so that I can check it.
23. As the learner, I want source previews pinned to a commit, so that a citation still points at the right lines after the code changes.
24. As the learner, I want each chapter to stay inside one phase, so that the summary respects the order in which ideas were taught.
25. As the learner, I want a visible marker where the summary crosses from one phase to the next, so that I know when the context changed.
26. As the learner, I want the summary to reorganise material from inside a phase freely, so that it follows the topic, not the lesson boundaries.
27. As the learner, I want the summary to say nothing the lessons and labs do not establish, so that it never teaches something new by accident.
28. As the learner, I want planned or unbuilt capabilities labelled once in one table, so that I do not confuse a plan with shipped code.
29. As the learner, I want unshipped lessons left out, so that a summary never presents provisional roadmap rows as taught.
30. As the learner, I want the summary to work offline as a standalone page set, so that I can read it anywhere.
31. As the learner, I want light and dark themes, so that it is readable in any setting.
32. As the learner, I want the summary prose to follow the course's style profile, so that it is as readable as the lessons.
33. As the learner, I want summaries kept in one known place, so that I can find all of them.
34. As the learner, I want a list of existing summaries with their topic, scope and freshness, so that I know which to read and which to rebuild.
35. As the course author, I want summaries to be one command away through a skill, so that I do not repeat the manual LangGraph process.
36. As the course author, I want the skill to refuse a request with no supporting graph nodes, so that it never produces an empty or invented summary.
37. As the course author, I want the skill to refuse a source outside the requested scope, so that the scope rule is enforced, not hoped for.
38. As the course author, I want the skill to refuse any term not in the term registry, so that the glossary rule is enforced mechanically.
39. As the course author, I want a refused term reported with the panel that used it, so that I can either register it or remove it.
40. As the course author, I want the skill to refuse a panel count outside 5 to 30, so that summaries stay within the agreed sizes.
41. As the course author, I want the skill to refuse a chapter that mixes phases, so that phase boundaries cannot be crossed by mistake.
42. As the course author, I want the skill to warn when the graph snapshot is older than the current commit, so that I know the structure may be stale.
43. As the course author, I want the skill to use the existing graph and not rebuild it silently, so that a summary never changes the shared graph as a side effect.
44. As the course author, I want every summary to record the graph commit, graph hash and queries used, so that the structure can be reproduced.
45. As the course author, I want every summary to keep Archify's finalize receipts, so that its delivery checks are on record.
46. As the course author, I want a manifest per summary listing chapters, panels, sources, terms and pins, so that later tools can compile it.
47. As the course author, I want panel ids to stay stable across rebuilds when the content's source is unchanged, so that later compiled assets do not break their links.
48. As the course author, I want a summary rebuilt from the same request to produce the same plan, so that rebuilds are predictable.
49. As the course author, I want each Archify chapter to stay within Archify's per-document limits, so that finalize does not fail on size.
50. As the course author, I want a failed Archify finalize reported and no partial summary published, so that a broken summary never looks finished.
51. As the course author, I want shipping a new lesson to mark affected summaries as stale, so that summaries track the course without manual auditing.
52. As the course author, I want stale summaries rebuilt only on request, so that lesson authoring stays one lesson at a time.
53. As the course author, I want the lesson-authoring workflow unchanged apart from that bookkeeping step, so that traditional lessons stay the primary teaching unit.
54. As the course author, I want the constitution to name Graphify and Archify as the governing tools for summaries, so that their role is binding.
55. As the course author, I want the constitution to state what a summary may and may not contain, so that a summary can be judged against a rule.
56. As the course author, I want the amendment recorded as a dated update in the notes file, so that the decision has a history.
57. As the course author, I want the existing LangGraph explainer rebuilt in the new system and the hand-made copy marked as a pre-system example, so that there is one way to make a summary.
58. As the course author, I want summaries exempt from the lesson word budget and lesson anatomy, so that the lesson rules do not fight a different format.
59. As the course author, I want summaries still bound by the term gate and the sentence rules, so that readability does not regress.
60. As the course author, I want the mechanical style checks to run on summary drafts, so that the same linter guards both lessons and summaries.
61. As a future book compiler, I want a stable, ordered list of chapters and panels with their text and diagrams, so that I can lay them out as a book.
62. As a future book compiler, I want one shared glossary across summaries, so that a book built from several summaries has one consistent glossary.
63. As a future book compiler, I want each panel's sources and pins, so that a printed edition can carry citations.
64. As a future book compiler, I want diagrams available as static exports, so that they can be printed.
65. As an agent running the skill, I want a fixed procedure for turning a topic into graph queries, so that different sessions produce comparable summaries.
66. As an agent running the skill, I want the planner to tell me which chapters and panels to write and which sources each may cite, so that I write inside a checked plan.
67. As an agent running the skill, I want one check command that validates my drafts against the plan before Archify runs, so that scope and term errors are caught early.
68. As an agent running the skill, I want the skill to refuse inferred graph edges as evidence of runtime behaviour, so that structure from proximity is never presented as fact.

## Implementation Decisions

### Modules

- **The meta-summary skill.** A new repo-local skill beside the lesson-authoring skill. It holds the procedure: read the request, run the planner, run scoped Graphify queries, write chapter drafts in Archify's explainer format, run the check, run Archify finalize per chapter, build the hub, and report. It loads the style profile and the term registry, as the lesson-authoring skill does. It holds procedure only. The summary tool holds every enforceable rule.
- **The summary tool.** A dependency-free Node tool in the workspace's tools folder, beside the lesson linter. It is the single tested seam. It has three commands and one mode:
  - `plan` takes a summary request and the graph snapshot, and writes a plan.
  - `check` takes a plan and the chapter drafts, and reports violations.
  - `hub` takes a checked plan and the finalised chapters, and writes the hub page and the manifest.
  - A staleness mode lists summaries that the course has moved past.
- **The lesson linter** gains a mode that lints Archify explainer drafts, so the style profile's mechanical rules run on summary prose. The two modes share one copy of the rule data.
- **The lesson-authoring skill** gains one bookkeeping step. After a lesson ships, it runs the staleness mode and lists affected summaries in the notes update.
- **The constitution** gains a new Article for summaries (see below).

### The summary request

The skill writes a request as a small structured file, from the learner's words. Its decision-rich shape:

```ts
type SummaryRequest = {
  slug: string;               // stable id, kebab-case
  topic: string;              // the learner's words
  seeds: string[];            // exact graph node ids or vocabulary tokens chosen by the agent
  phases: number[];           // phases in scope; non-empty
  lessons?: [string, string]; // optional inclusive lesson range inside those phases
  panels: number;             // target, 5..30; default 12
  audience?: "review" | "overview"; // review: dense; overview: big picture, fewer panels per chapter
};
```

### The plan

- The planner reads the graph snapshot only. It never rebuilds or updates the graph.
- It resolves seeds, then expands by graph neighbourhood within the scope. A node is in scope only if its source file is a shipped lesson in a requested phase, that lesson's lab, or an ADR the lab or lesson cites.
- The roadmap's status column decides what counts as shipped. Provisional rows are out of scope.
- It groups in-scope nodes into chapters. A chapter belongs to exactly one phase. Inside a phase, graph communities and relationships decide the grouping, not lesson boundaries.
- It orders chapters by phase, then by the earliest lesson each chapter draws on.
- Each panel is a whole unit of the graph: one node, one community's nodes from one source file, or one community. The planner picks the grouping whose panel total is closest to the requested count and within 5 to 30, so the count is a target, not an exact number. Each chapter has at least one panel. Each panel lists the graph nodes it covers and the sources it may cite. *(Amended 2026-12-15 by user decision: stable panel ids take priority over an exact count.)*
- It derives traversal links between panels from graph edges between their nodes. Only edges marked as extracted count. Inferred edges never become links or evidence.
- It refuses when the seeds resolve to no in-scope nodes, when the panel count cannot cover the chapters, or when no grouping gives 5 to 30 panels.
- The plan is deterministic for a given request and graph hash. Panel ids derive from the phase's chapter id and the panel's sorted node ids. Because a panel is a whole graph unit, its id survives any graph change that does not touch its own nodes, under the same grouping. A diagram split does not change it.
- It records the graph's built-at commit, the graph hash, and the current commit. It warns when the commits differ.

### Chapter rendering

- Each chapter is one Archify explainer document. Archify allows at most four native diagrams per document, so the planner splits a chapter that needs more.
- Chapter drafts use Archify's explainer syntax: conclusion first, one panel per heading, `@source` citations with path, line range and pinned revision, and `@steps` for animated walkthroughs.
- Each chapter goes through Archify's `finalize explainer`, and its receipt is kept beside it. A non-passing receipt stops the build, and no hub is written.
- Diagrams are also exported as static images for later print use: light and dark SVG at `<chapter-id>.diagrams/<diagram-id>-<theme>.svg` beside the chapter. `hub` refuses a chapter diagram without both (`EXPORT-missing`). *(Amended 2026-12-16, ticket 07.)*

### The hub page

- One standalone HTML page per summary, offline, with light and dark themes.
- It holds the conclusion, the table of contents (chapters, then panels), the glossary, the phase markers, and a navigator over the in-scope subgraph.
- Clicking a graph node lists and links the panels that cover it. Each glossary entry links to its panels and to the lesson that introduced the term.
- The hub holds all traversal: each panel's entry links into its chapter page and lists the panel's nodes, its related panels, and its previous and next panels. Panel-to-panel traversal links come from the plan. Chapter pages carry no links back to the hub. *(Amended 2026-12-16 by user decision, twice: finalize receipts pin the chapter pages' bytes, and Archify 3.3.5 refuses relative links in a draft, so traversal lives in the hub only.)*
- The hub's own prose is bound by the style profile and checked like the chapters.

### Glossary and nomenclature

- The term registry in the wiki's terms folder is the only source of glossary entries. The summary glossary copies each term's first-use definition and its introducing lesson.
- A word in summary prose must pass the course's term gate: ordinary English, a registered Technical Name, or a literal code identifier.
- A summary never registers a new Technical Name. An unregistered term is a check failure. The author registers it through normal lesson bookkeeping, or removes it.
- A summary across several phases uses each term's single definition. It does not redefine a term per phase.

### Rules the check enforces

- Every `@source` path is in the plan's allowed sources for that panel.
- Every source line range exists at the pinned revision.
- No chapter cites sources from more than one phase.
- No term outside the registry, and no banned word or coinage from the style profile.
- Panel count is within 5 to 30, and matches the plan.
- Every diagram has an `id=`, which names its exports, and a chapter has at most four. All chapters pin one `repo_revision`. *(Added 2026-12-16, ticket 07 review.)*
- The status of any planned or unbuilt capability appears once, in one table near the end of the last chapter, using the constitution's existing labels.

### The manifest

The `hub` command writes it. Its decision-rich shape:

```ts
type SummaryManifest = {
  slug: string; topic: string; phases: number[];
  graph: { builtAtCommit: string; sha256: string; queries: string[] };
  revision: string; // commit all sources are pinned to
  chapters: {
    id: string; phase: number; title: string; file: string; receipt: string;
    diagrams: { id: string; panel: string; light: string; dark: string }[]; // static SVG exports
    panels: {
      id: string; title: string; nodes: string[]; sources: string[]; terms: string[];
      prev: string | null; next: string | null; related: string[]; // panel ids, reading order
    }[];
  }[];
  glossary: { slug: string; term: string; lesson: string; definition: string; panels: string[] }[];
  navigator: { nodes: { id: string; label: string; source: string; panels: string[] }[]; edges: [string, string][] };
  lessonsCovered: string[]; // read by the staleness mode
  range: [string, string] | null; // the request's lesson range; staleness ignores lessons outside it
};
```

*(Amended 2026-12-16, ticket 05: `prev`, `next`, `related`, the glossary `definition` and `navigator` record the hub's traversal data for a later compiler. The plan carries `related` on each panel and the `navigator` subgraph, both from extracted edges only.)*

### Staleness

- The staleness mode reads every manifest and the roadmap. It lists a summary as stale when one of its phases gained a shipped lesson not in `lessonsCovered`, or when its graph commit is older than the latest graph build.
- It lists stale summaries and never rebuilds them.

### Location and the existing example

- Summaries live in one dedicated folder at the repository root, one subfolder per slug. They do not live in Graphify's output folder, which belongs to Graphify.
- The LangGraph explainer is rebuilt as the first summary under the new system. The hand-made copy is then labelled as a pre-system example. It is not deleted without the user's approval.

### Constitution amendment

- A new Article defines a meta-lesson summary: its tools, its scope rule, its phase rule, its size range, its glossary rule, and its relation to lessons.
- Per Article VII, the amendment states what it displaces. Summaries are exempt from Article II (lesson anatomy) and from the 2,000-word lesson budget. The 5 to 30 panel range replaces the word budget. Summaries stay bound by Article III.7 (do not coin), Article III.9 (status labels once, in one table), and the rest of Article VIII.
- The amendment names Graphify as the authority for summary structure, and Archify as the authority for summary rendering and delivery checks.
- The amendment is recorded as a dated update in the notes file. The governing-documents table gains a row for summaries.

## Testing Decisions

- **A good test checks external behaviour only.** It gives the summary tool a request, a graph and drafts, and asserts on the plan, the check report, the hub and the manifest. It never asserts on internal helpers or intermediate data.
- **One seam.** All tests drive the summary tool's three commands and its staleness mode. The user confirmed this seam.
- **Fixtures.** A small hand-built graph in Graphify's node-link format, with two phases, a few lessons, lab files, one ADR, extracted and inferred edges, and two communities. A small roadmap and a small term registry sit beside it.
- **Plan tests:** seeds resolve to in-scope nodes; out-of-phase and unshipped nodes are excluded; chapters never mix phases; panel counts are distributed and bounded; inferred edges produce no links; the same request and graph produce identical plans; panel ids survive an unrelated graph change; a stale graph produces a warning.
- **Check tests:** an out-of-scope source, a missing line range, a cross-phase chapter, an unregistered term, a banned word and an out-of-range panel count each produce one named failure. A clean draft passes.
- **Hub tests:** the hub links every glossary term to its panels, every graph node to its panels, and every panel to its neighbours. The manifest matches the plan. A missing or failing finalize receipt stops the hub.
- **Staleness tests:** a newly shipped lesson in a covered phase marks the summary stale. A lesson in another phase does not.
- **Archify is not re-tested.** Its finalize receipt is the external check for rendering and delivery, and the hub refuses to build without passing receipts.
- **Prior art:** the lesson linter is the model for a dependency-free tool with named rule ids and a non-zero exit on error. The lab packages' Vitest suites with recorded fixtures are the model for offline, fixture-driven tests.

## Out of Scope

- Compiling summaries into books or other assets. The manifest prepares for it. The compiler is a later spec.
- Changing how lessons are authored, beyond the one staleness bookkeeping step.
- Retro-editing shipped lessons.
- Rebuilding or updating the Graphify graph as part of making a summary.
- Registering new Technical Names from inside a summary.
- Teaching anything the shipped lessons and labs do not establish, including unshipped roadmap rows and Hermes OS capabilities beyond what the lessons cite.
- Visual or perceptual review of the rendered pages beyond Archify's own gates.
- Publishing summaries to any external service.
- Adding the wiki or ADRs to the Graphify graph's inputs. The graph covers the labs and lessons only. Widening it is a separate decision.

## Further Notes

- **Archify's limits shape the design.** An Archify explainer is one page with at most four native diagrams. That is why a summary is a hub plus one explainer per chapter, not one long page.
- **The graph covers less than the course.** It holds lab code and lesson documents. ADRs appear only as referenced nodes. The skill reads the term registry directly, not through the graph.
- **The LangGraph example's audit sets the evidence discipline.** Broad queries served discovery only. Narrowed, seeded queries gave the structure. Extracted edges were verified in source. Inferred edges were never used as proof.
- **Graphify query memory.** The skill may save query feedback to Graphify's memory folder, as the example did, without updating the graph.
- **Archify version.** The example used Archify 3.3.5. Per Article IV.1, the skill pins the version it was verified against.

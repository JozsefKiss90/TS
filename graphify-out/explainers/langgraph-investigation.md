# LangGraph investigation audit

## Identity

- Repository: https://github.com/JozsefKiss90/TS
- Revision and graph built-at revision: `47a044493becde71515dc0c3546c085a0bdedd80`.
- Graph: `graphify-out/graph.json`, 1,678 nodes.
- Original graph SHA-256: `acbaf9dac4870a7e7d13a7a8aa52e599189897075e62cf5eea96b858f1fe1309`.
- Existing graph queried only. No rebuild, update, detection, or extraction.
- New graph extraction tokens: 0. Overall model token use not measured here.
- Worktree was already dirty. Within scope, `walker.ts` ignores `model_profile` and `model_timing` metadata and retains original line positions; committed walker inspected separately with `git show HEAD:...`. All HTML citations pin committed HEAD, not these changes.

## Graph vocabulary and queries

Read node labels first; extracted graph vocabulary into `graphify-out/.vocab.txt`.
Selected exact vocabulary tokens: workflow, graph, spec, admission, interpreter, walker, handler, engine, checkpoint, interrupt, resume, skip.

Initial BFS queries:

```bash
graphify query "workflow spec admission cut" --budget 1800
graphify query "interpreter walker handler engine port" --budget 1800
graphify query "lang checkpoint interrupt resume" --budget 2200
graphify query "decision skip" --budget 1800
```

These broad results were noisy and truncated. In particular `decision skip` seeded compiler `skipLibCheck` and `GateDecision`, not the ADR. They were discovery only, not evidence of runtime behavior.

Narrowed queries:

```bash
graphify query "workflow admission" --seed admitWorkflowGraph --depth 1 --budget 1800
graphify query "interpreter walker handler" --seed hermes_sdk_lab_12_workflow_graph_src_interpreter_rungraph --depth 1 --no-tests --budget 2000
graphify query "checkpoint interrupt resume" --seed "Native interrupt and Command resume" --depth 1 --budget 1800
graphify query "skip" --seed lessons_0021_the_spec_decides_the_graph_adr_0001 --depth 1 --budget 2000
graphify query "spec cut" --seed graphForSpec --depth 1 --no-tests --budget 1800
```

Ambiguous `runGraph` and ADR seeds were retried with exact IDs. `--no-tests` reports 1,473 nodes in its filtered view; this is not graph shrinkage.

Selected explicit graph relationships:

- `graphForSpec() --calls [EXTRACTED]--> admitWorkflowGraph()` at `hermes-sdk-lab/13-graph-orchestration/src/graph-for-spec.ts:121`.
- `drive() --calls [EXTRACTED]--> runGraph()` at `hermes-sdk-lab/12-workflow-graph/src/handlers.ts:562`.
- Native `runGraph() --calls [EXTRACTED]--> findOpenEdge()` at `hermes-sdk-lab/12-workflow-graph/src/interpreter.ts:119`.
- `Native interrupt and Command resume --references [EXTRACTED]--> LangGraph checkpointer and thread`, graph edge source location `§4, lines 148–179` in lesson 0020.
- Lesson 0021 cites the ADR concept at `§4, lines 181–197`; ADR concept references the engine port at lines 194–197.
- `main.ts --indirect_call [INFERRED context=collection]--> partD_threeSpecsThreeGraphs()` at lab 13 `main.ts:220`. Not used as runtime proof.

`graphify reflect --if-stale` found zero earlier query memories; no preferred evidence or corrections were available.

## Source verification

The complete Archify draft beside this file contains the citation map and exact inclusive ranges.
Main evidence:

- Strict policy/admission: lab 12 `src/workflow-graph.ts:35–119`.
- Native engine behavior: lab 12 `src/interpreter.ts:85–131`.
- Shared current-node work and verdict semantics: lab 12 `src/handlers.ts:331–447`.
- Port wiring and terminal reporting: lab 12 `src/handlers.ts:479–570`.
- Edge check and walker: committed lab 12 `src/walker.ts:65–149`.
- Checkpoint shape: lab 12 `src/checkpoint.ts:22–43`.
- File write: lab 12 `src/main.ts:175–188`; trace append: `335–339`.
- Queue/state update: lab 12 `src/queue.ts:27–49`; actual verdict file write/resume: `src/main.ts:426–476`.
- Framework node/arrival/router: lab 13 `src/langgraph-runner.ts:125–189`; Command: `216–230`; port: `234–244`.
- Thread API: lab 13 `src/job-thread.ts:28–98`.
- Spec cuts/re-admission: lab 13 `src/graph-for-spec.ts:65–130`; same-spec dispatch: `src/dispatch.ts:15–22`.
- Actual substitution: lab 13 `vitest.config.ts:18–39`, `tests/port.test.ts:20–33`.
- Evaluated replay assertions: lab 13 `tests/native-resume.test.ts:48–125`.
- Decision: `docs/adr/0001-skip-langgraph-js-keep-the-port.md:20–66`.
- Lessons: 0017 `91–228`; 0018 `87–155`; 0019 `29–170`; 0020 `127–205`; 0021 `138–205`.

Explicit call relationships were verified in source. Conclusions about retained ownership synthesize the implementation and accepted ADR; they are not deductions from community names, graph proximity, or inferred edges.

## Fresh tests and limits

Command from `hermes-sdk-lab/`:

```bash
pnpm --filter 12-workflow-graph --filter 13-graph-orchestration test
```

Lab 12: 66 passed, 8 failed, total 74. Eight failures are ENOENT for missing recorded JSONL fixtures from labs 07 and 11. Lab 13 also reported missing fixtures from labs 07, 11, and 12; pnpm terminated that concurrent suite after lab 12 failed, so no complete lab 13 total is claimed.

Separate command from lab 13:

```bash
pnpm exec vitest run tests/native-resume.test.ts tests/port.test.ts tests/bound.test.ts tests/job-graph-run.test.ts
```

Four files and all 14 tests passed. No source was changed and no fixtures were fabricated.

Historical 107/107 measurement is from the README, not a fresh result.
Only MemorySaver in-process LangGraph resume is established. Durable saves, shared-worker coordination, identity-bound approvals, atomic trace/checkpoint commit, and exactly-once side effects are not established. Earlier lesson “planned” labels are historical snapshots; later lessons and present code supersede them where implemented.

## Archify delivery

Output: `graphify-out/explainers/langgraph-and-graph-orchestration.html`.
Editable input: `langgraph-and-graph-orchestration.archify.md`.

`finalize explainer` passed validation, delivery, and artifact checking with zero diagnostics. The page embeds one architecture and two sequence diagrams. Initial self-message syntax was repaired into real participant exchanges with internal actions labelled on those exchanges; no fictitious participant was introduced.

Explainer finalize does not run browser checks. No browser or perceptual review is claimed. The output is a standalone HTML with embedded assets and committed-source citation previews.

Receipt: `langgraph-and-graph-orchestration.finalize-summary.json`.
Graphify query feedback was saved to `graphify-out/memory/` without updating the graph.

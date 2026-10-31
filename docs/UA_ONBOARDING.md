# Onboarding guide

Generated from the Understand Anything knowledge graph (`.ua/knowledge-graph.json`) on 2026-10-31.

> **Freshness.** The graph was built at commit `283f389`. HEAD is `1b0067d`. Three files changed in between and are not reflected below: `docs/understand-anything.md`, `tools/ua-bridge-wiki.mjs`, `tools/ua-scenario-overlay.mjs`. Run `/understand` to refresh the graph.

## 1. Project overview

| Field | Value |
|---|---|
| Name | Hermes teaching workspace (graph name: "Wiki index") |
| Languages | TypeScript, HTML, Markdown, JSON, JSON Lines, YAML |
| Frameworks | pnpm workspaces, TypeScript, tsx, Mermaid, karpathy-wiki |
| Graph size | 918 nodes, 3,756 edges, 16 layers, 20 tour steps |

This repo is a `teach`-skill teaching workspace. It holds 29 HTML lessons, a pnpm TypeScript lab (`hermes-sdk-lab`, 16 mock-first packages), an Obsidian wiki, and the governing documents. Together they build the **Hermes Spec-to-Evidence Loop**, the control plane of Hermes OS.

There is no README. The project describes itself through three documents. Read them in this order:

1. `CLAUDE.md`. The constitution. Eight Articles fix what a lesson must ship and the readability budgets it must meet.
2. `MISSION.md`. Why the course exists, its success criteria, and what is out of scope.
3. `ROADMAP.md`. Phases 0 to 6, one row per lesson, with status.

Two wiki notes bind every lesson: `wiki/course/course-spine.md` (the thematic spine) and `wiki/course/hermes-integration.md` (the integration scenario, steps S1 to S9).

## 2. Architecture layers

The graph groups the repo into ten code layers and six wiki layers. The code layers follow the lab packages in teaching order.

### Governance and decision records

`CLAUDE.md`, `MISSION.md`, `ROADMAP.md`, `RESOURCES.md`, the three ADRs under `docs/adr/`, and the knowledge-graph runbook `docs/understand-anything.md`. These bind every other layer.

### Course lessons

The 29 pages under `lessons/`. Each page carries a phase tag and a lab tag pointing at the package it exercises. Lessons 0006a and 0006b are supplements to lesson 0006 and are flagged in the constitution as defect signals.

### Lab workspace tooling

`hermes-sdk-lab/package.json`, `pnpm-workspace.yaml`, and `tsconfig.base.json`. Every numbered package extends the base config: nodenext resolution, strict mode, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, and `noEmit` because tsx runs the `.ts` files directly.

### Model gateway and HTTP foundations (packages 01 to 05)

Raw fetch against a mock Messages API server, the Anthropic SDK with typed errors, SSE streaming and cancellation, Zod validation at the wire boundary, and the first `ModelGateway` port with a fake and an Anthropic adapter.

### Spec-to-Evidence Loop core (packages 06 to 08)

The `TaskSpec` contract and admission gate, the tool-use supervisor loop with bounds, approval gates, the durable JSON Lines trace, and offline tests with recorded replay fixtures. This is the most-imported code in the repo. `trace.ts`, `task-spec.ts`, and `gateway.ts` in package 07 are the shared domain core for every later stage.

### Evidence and MCP (packages 09 to 11)

A stdio MCP server over an in-memory knowledge graph, an evidence schema with provenance modelled on W3C PROV-DM, a `KnowledgeGraph` port with an export adapter and recorded search fixtures, and the Context Pack that feeds evidence into the loop before dispatch.

### Workflow graph and orchestration (packages 12 and 13)

The job lifecycle written as a JSON workflow graph, its interpreter, guards, checkpoints, approval queue, and trace walker. Package 13 runs the same graph on LangGraph.js behind the same `runGraph` signature, prunes the graph per `TaskSpec`, and keeps the framework behind a module-swap seam.

### Reliability, cost, and observability (packages 14 and 15)

Cost reports computed from traces with a pinned price table, artifact validation and atomic landing of run outputs, and an OpenTelemetry exporter with read-back verification of spans.

### Benchmark and regression gate (package 16)

Golden tasks, five graders, a seeded deterministic gateway, planted defects, multi-run trials with pass rate and pass^k, and the regression gate that compares against the frozen benchmark-v1 baseline.

### Wiki layers

Six layers hold the Obsidian wiki articles: course governance (7 articles) and one layer per phase (Phase 0: 38, Phase 1: 39, Phase 2: 15, Phase 3: 20, Phase 4: 29). These are glossary term notes under `wiki/terms/` and lesson-map notes under `wiki/lessons/`.

## 3. Key concepts

**Ports and adapters.** Every external dependency sits below a port the domain owns. `ModelGateway` hides the Anthropic SDK. `KnowledgeGraph` hides the graph export. `EvidencePort` hides MCP. `ApprovalPort` hides the operator. Each port has a fake, so the loop runs with nothing listening on a network socket.

**Admission by parse.** Untrusted JSON becomes a typed value only through a Zod schema with cross-field refinements. This applies to the `TaskSpec`, the workflow graph, checkpoints, evidence bundles, the Context Pack, golden tasks, baselines, and trace lines. A refusal is data, not an exception.

**Mock-first.** No live API calls. Package 01's `mock-server.ts` stands in for the Messages API for packages 01 to 08, with faithful error shapes and SSE. Later packages replay recorded fixtures.

**The trace is what happened.** `trace.ts` defines an append-only JSON Lines event vocabulary as a discriminated union. The cost report, the artifact, the OpenTelemetry spans, the workflow-graph walker, and the benchmark graders all read the trace rather than in-memory state.

**The graph is data.** The job lifecycle lives in `graphs/job-lifecycle.json`: thirteen states, six guards, guarded edges. The interpreter refuses a move the graph does not hold before it happens. Package 13 cuts that graph per spec so a run can never disagree with its spec.

**Three graphs never merge.** Knowledge (what Hermes knows), workflow (what it may do), and trace (what it did) stay separate. See `wiki/course/hermes-integration.md`.

**Decisions are recorded.** ADR 0001 skips LangGraph.js but keeps the port. ADR 0002 adopts OTLP as the export format. ADR 0003 freezes benchmark-v1 by sha256 hash. Promotion of the baseline requires an accepted ADR naming the hash.

**Readability is a shipping requirement.** `docs/style/ste-profile.md` binds lesson prose. `tools/lesson-lint.mjs` enforces the budgets mechanically.

## 4. Guided tour

Fourteen steps through the code, then six through the wiki.

1. **The governing documents.** `CLAUDE.md`, `MISSION.md`, `ROADMAP.md`.
2. **Workspace and raw HTTP.** Lesson 0002. `pnpm-workspace.yaml`, `tsconfig.base.json`, `01-raw-http/src/mock-server.ts`, `01-raw-http/src/client.ts`.
3. **SDK, streaming, and validation.** Lessons 0003 to 0005. `03-streaming-and-cancellation/src/client.ts`, `04-validate-the-boundary/src/client.ts`.
4. **The model gateway port.** Lesson 0006. `05-model-gateway/src/gateway.ts`, `anthropic-gateway.ts`, `fake-gateway.ts`, `supervisor.ts`.
5. **The TaskSpec contract.** Lesson 0007. `06-taskspec/src/task-spec.ts`, `main.ts`, `specs/audit-atlas.json`, `specs/over-ceiling.json`.
6. **The tool loop and its bounds.** Lessons 0008 and 0009. `07-tool-loop/src/supervisor.ts`, `tools.ts`, `task-spec.ts`.
7. **Approval gates and the trace.** Lessons 0010 and 0011. `07-tool-loop/src/approval.ts`, `trace.ts`, `gateway.ts`.
8. **Offline by construction.** Lesson 0012. `08-tested-adapters/src/replay.ts`, `record-fixtures.ts`, `fixtures/tool-ask.json`, `tests/loop-offline.test.ts`.
9. **MCP servers and evidence.** Lessons 0013 and 0014. `09-mcp-server/src/server.ts`, `10-graph-evidence/src/evidence.ts`, `graph-port.ts`.
10. **Evidence enters the loop.** Lessons 0015 and 0016. `10-graph-evidence/src/build-server.ts`, `11-evidence-in-the-loop/src/context-pack.ts`, `mcp-evidence.ts`.
11. **The workflow graph as data.** Lessons 0017 and 0018. `12-workflow-graph/graphs/job-lifecycle.json`, `src/workflow-graph.ts`, `src/interpreter.ts`.
12. **Orchestration and the LangGraph port.** Lessons 0020 and 0021. `13-graph-orchestration/src/langgraph-runner.ts`, `graph-for-spec.ts`, `docs/adr/0001-skip-langgraph-js-keep-the-port.md`.
13. **Cost, landing, and OpenTelemetry.** Lessons 0022 to 0024. `14-reliability/src/cost-report.ts`, `landing.ts`, `15-opentelemetry/src/telemetry.ts`.
14. **Benchmark and the regression gate.** Lessons 0025 to 0027. `16-benchmark/src/trials.ts`, `gate.ts`.
15. **Course governance wiki.** `wiki/course/COURSE.md`, `course-spine.md`, `hermes-integration.md`.
16. **Phase 0 wiki.** Lesson maps 0001 to 0005 and their term notes.
17. **Phase 1 wiki.** Lesson maps 0006 to 0012.
18. **Phase 2 wiki.** Lesson maps 0013 to 0016.
19. **Phase 3 wiki.** Lesson maps 0017 to 0021.
20. **Phase 4 wiki.** Lesson maps 0022 to 0027.

## 5. File map

Paths under `hermes-sdk-lab/` are shortened to the package folder. Each package also has a `README.md` with the commands, a `package.json`, and a `tsconfig.json` that extends the base.

### Governance

| File | Purpose |
|---|---|
| `CLAUDE.md` | Constitution. Eight Articles on what a lesson ships, its anatomy, explanation standards, evidence, quizzes, sequence, supplements, readability. |
| `MISSION.md` | Why the course exists, six success criteria, constraints, out of scope. |
| `ROADMAP.md` | Phases 0 to 6 with goals, entry and exit criteria, and one row per lesson. |
| `RESOURCES.md` | Primary sources per phase. |
| `docs/adr/0001-*.md` | Skip LangGraph.js as the engine, keep the `runGraph` port. |
| `docs/adr/0002-*.md` | Adopt OTLP via OpenTelemetry JS as the export format. |
| `docs/adr/0003-*.md` | Freeze benchmark-v1 by hash and name the seeded-fake scorecard as baseline. |
| `docs/understand-anything.md` | Runbook for building this knowledge graph. |

### Foundations (01 to 05)

| File | Purpose |
|---|---|
| `01-raw-http/src/mock-server.ts` | Local stand-in for the Messages API used by packages 01 to 08. Enforces auth, version, and body contract. Speaks SSE. Simulates rate limits and drift via `x-mock-scenario`. |
| `01-raw-http/src/client.ts` | Bare `fetch` against the mock. Shows the six responsibilities the SDK later absorbs. |
| `02-model-client-sdk/src/client.ts` | Same request through `@anthropic-ai/sdk` with `baseURL` pointed at the mock. Classifies SDK errors. |
| `03-streaming-and-cancellation/src/client.ts` | Raw SSE iteration, the `stream()` helper, and an abort mid-stream. |
| `04-validate-the-boundary/src/client.ts` | A type assertion versus a Zod parse at the wire. The drift scenario corrupts the assertion silently. |
| `05-model-gateway/src/gateway.ts` | The first `ModelGateway` port. Imports nothing. |
| `05-model-gateway/src/anthropic-gateway.ts` | SDK adapter below the port. Three translations. |
| `05-model-gateway/src/fake-gateway.ts` | Scripted in-process fake that records each call. |
| `05-model-gateway/src/supervisor.ts` | `superviseOneCall`: one prompt through any gateway into a `JobReport`. |

### Loop core (06 to 08)

| File | Purpose |
|---|---|
| `06-taskspec/src/task-spec.ts` | First `TaskSpec` schema with defaults and a cross-field refinement. `admitTaskSpec`. |
| `06-taskspec/specs/*.json` | One valid spec and three deliberately invalid ones. |
| `07-tool-loop/src/gateway.ts` | The model-boundary port with tool specs, tool calls, transcript turns. Imported by 24 nodes. |
| `07-tool-loop/src/task-spec.ts` | Full `TaskSpec`: allowed tools, approval rules, call cap, token ceiling, deadline, evidence queries. Imported by 23 nodes. |
| `07-tool-loop/src/trace.ts` | Trace event vocabulary as a Zod discriminated union, `parseTrace`, `rebuildResumePoint`. Imported by 38 nodes. The single most depended-on file. |
| `07-tool-loop/src/supervisor.ts` | `runTask`: the model and tool loop under a spec, enforcing caps, budgets, deadlines, the approval gate, and evidence grounding. |
| `07-tool-loop/src/tools.ts` | Tool registry with Zod input schemas. Offers the permitted subset as JSON Schema. |
| `07-tool-loop/src/approval.ts` | Pure gate: permission lists become `not_permitted`, `auto`, or `hold`. `ApprovalPort`. |
| `07-tool-loop/src/anthropic-gateway.ts` | Streaming SDK adapter that assembles tool calls from deltas. |
| `07-tool-loop/src/trace-story.ts`, `read-trace.ts` | Render a trace as a human timeline. |
| `07-tool-loop/src/issues.ts` | Shared Zod issue formatter for every admission boundary. |
| `07-tool-loop/specs/*.json` | Seven specs that drive the twelve runnable parts of `main.ts`. |
| `08-tested-adapters/src/replay.ts` | `RecordedExchange` schema and a scripted `replayFetch`. |
| `08-tested-adapters/src/record-fixtures.ts` | Records real exchanges with the mock into replayable JSON. |
| `08-tested-adapters/tests/*.test.ts` | Six vitest suites, 29 tests, proving the whole loop offline. |
| `08-tested-adapters/fixtures/*.json` | Recorded 401, 429, two-call audit job, and one tampered fixture. |

### Evidence and MCP (09 to 11)

| File | Purpose |
|---|---|
| `09-mcp-server/src/graph.ts` | Eight-node in-memory graph standing in for the Python `dev_graph`. |
| `09-mcp-server/src/server.ts` | Minimal MCP server over stdio: one tool, one static resource, one resource template. |
| `09-mcp-server/probe.jsonl` | Seven JSON-RPC frames to pipe into the server. |
| `10-graph-evidence/src/evidence.ts` | `EvidenceItem` and `EvidenceBundle` with provenance and a closed five-label confidence list. Imported by 18 nodes. |
| `10-graph-evidence/src/graph-port.ts` | The `KnowledgeGraph` port. |
| `10-graph-evidence/src/export-adapter.ts` | Adapter over `data/graph-export.json`. Parses snake_case export, translates to domain shape. |
| `10-graph-evidence/src/fake-graph.ts` | In-memory fake with fixed clock and query recording. |
| `10-graph-evidence/src/build-server.ts` | Builds the evidence MCP server as a function of the port, so it runs in memory for tests. |
| `10-graph-evidence/src/fixtures.ts`, `record-fixtures.ts` | Recorded MCP call schema, loaders, and recorder. |
| `10-graph-evidence/fixtures/*.json` | Hit, miss, and limit-1 recorded searches. |
| `11-evidence-in-the-loop/src/context-pack.ts` | `EvidencePort`, `ContextPackSchema` with four admissibility rules, pack assembly. |
| `11-evidence-in-the-loop/src/mcp-evidence.ts` | `McpEvidenceAdapter` over stdio to package 10's server. |
| `11-evidence-in-the-loop/specs/*.json` | Bare and grounded versions of the atlas audit. |

### Workflow graph (12 and 13)

| File | Purpose |
|---|---|
| `12-workflow-graph/graphs/job-lifecycle.json` | Thirteen states, six guards, guarded edges. The graph as data. |
| `12-workflow-graph/src/workflow-graph.ts` | Strict schema with four cross-field refinements. `admitWorkflowGraph`. Imported by 18 nodes. |
| `12-workflow-graph/src/guards.ts` | Six named guards as predicates over the trace event being left. |
| `12-workflow-graph/src/walker.ts` | `nodeFor` and `findOpenEdge`. Replays recorded traces against the graph. |
| `12-workflow-graph/src/interpreter.ts` | `runGraph`: one node per step, checkpoint per step, refuses illegal moves before they happen. |
| `12-workflow-graph/src/handlers.ts` | The supervisor split into one handler per graph node. `startJob`, `resumeJob`, `finishJob`. |
| `12-workflow-graph/src/job-state.ts`, `checkpoint.ts` | State carried between nodes and its on-disk parse. |
| `12-workflow-graph/src/queue.ts` | Approval queue as pure functions over checkpoints. |
| `12-workflow-graph/src/recordings.ts` | Lists the six recorded runs shared by labs 12, 14, 15, 16. |
| `13-graph-orchestration/src/langgraph-runner.ts` | `runGraph` reimplemented on LangGraph.js `StateGraph`, same signature. |
| `13-graph-orchestration/src/job-thread.ts` | Native pause and resume via `interrupt()` and `Command`. |
| `13-graph-orchestration/src/graph-for-spec.ts` | Cuts the lifecycle graph per `TaskSpec` by three removal rules. |
| `13-graph-orchestration/src/dispatch.ts` | One spec value both builds the graph and starts the job. |
| `13-graph-orchestration/vitest.config.ts` | Alias swap: lab 12's tests run unchanged against the LangGraph runner. |

### Reliability and observability (14 and 15)

| File | Purpose |
|---|---|
| `14-reliability/src/cost-report.ts` | Pairs trace lines into spans, prices tokens in micro-dollars, checks agreement with `job_ended`. |
| `14-reliability/src/prices.ts` | Pinned price table for two models. Imported by 20 nodes. |
| `14-reliability/src/artifact.ts` | Strict `ArtifactSchema` and pure builder for what a run leaves behind. |
| `14-reliability/src/landing.ts` | Writes one folder per run with atomic write-then-rename. |
| `14-reliability/src/run-and-land.ts` | Wraps a run so every event is appended as it happens and landed on return or throw. |
| `15-opentelemetry/src/telemetry.ts` | `TracerProvider` with an in-memory exporter. Keeps the lab offline. |
| `15-opentelemetry/src/conventions.ts` | GenAI semantic-convention attribute names as strings. |
| `15-opentelemetry/src/export-run.ts` | Emits a workflow span and one client span per model call from the cost report. |
| `15-opentelemetry/src/read-back.ts` | Rebuilds spans from exported `ReadableSpan` values for independent comparison. |

### Benchmark (16)

| File | Purpose |
|---|---|
| `16-benchmark/src/golden-task.ts` | Schema and loader for the golden-task file. Nests the `TaskSpec`. |
| `16-benchmark/src/graders.ts` | Five pure graders reading only the landed artifact and trace. |
| `16-benchmark/src/runner.ts` | Runs each task through `runAndLand` and grades the result. |
| `16-benchmark/src/fixture.ts`, `seeded-gateway.ts` | Turn recordings into scripted replies. Seeded weighted pick via mulberry32. |
| `16-benchmark/src/loop.ts` | `Loop` type and `REAL_LOOP` over lab 12's `startJob`. |
| `16-benchmark/src/defects.ts`, `gate-defects.ts` | Planted defects that the graders and gate must catch. |
| `16-benchmark/src/trials.ts` | n seeded runs per task. Pass rate and pass^k. Clock-free scorecard. |
| `16-benchmark/src/benchmark.ts` | Benchmark identity as sha256 over task file plus recordings. Baseline schema. |
| `16-benchmark/src/gate.ts` | Pure regression gate keyed by task, seed, grader. Refuses any regression. |
| `16-benchmark/src/promote.ts` | The only way the baseline moves. Requires an accepted ADR naming the hash. |
| `16-benchmark/tasks/*.json` | Golden, trials, and the frozen benchmark-v1 task lists. |
| `16-benchmark/baselines/benchmark-v1.json` | Committed baseline, n=20 k=4. |

## 6. Complexity hotspots

Approach these with the lesson open beside the code. The graph marks 26 file-level nodes as complex. The ones most likely to matter when you change behaviour:

| File | Why it is hard | Incoming dependencies |
|---|---|---|
| `07-tool-loop/src/trace.ts` | Every later stage reads it. A change to the event vocabulary ripples into the walker, cost report, graders, and OpenTelemetry export. | 38 |
| `07-tool-loop/src/supervisor.ts` | Enforces caps, budgets, deadlines, approval, and evidence grounding in one loop. Lab 12's handlers mirror its logic node by node. | 15 |
| `07-tool-loop/src/anthropic-gateway.ts` | Streams the reply and assembles tool calls from `input_json_delta` frames. The only place SDK shapes meet domain shapes. | |
| `12-workflow-graph/src/handlers.ts` | The supervisor as a handler table. `graph-run.test.ts` proves it matches the supervisor across nine scenarios. Keep both in step. | 14 |
| `13-graph-orchestration/src/langgraph-runner.ts` | Reimplements `runGraph` on a framework with its own recursion limit and interrupt model. | |
| `11-evidence-in-the-loop/src/context-pack.ts` | Four admissibility rules plus nested evidence refinements. Refusals here stop dispatch at zero cost. | |
| `14-reliability/src/cost-report.ts` | Span pairing and micro-dollar arithmetic must agree with `job_ended` to the token. | |
| `01-raw-http/src/mock-server.ts` | Eight packages depend on its error shapes and SSE framing. Change it and the recorded fixtures drift. | |

The `main.ts` entry points of packages 07, 11, 12, and 13 are also marked complex. They are CLI drivers with many runnable parts rather than domain logic. Read them to learn the commands, not the design.

Two documents are marked complex: `CLAUDE.md` and `ROADMAP.md`. Both are binding. Read `CLAUDE.md` in full before authoring anything.

## 7. First tasks for a new contributor

1. Read `CLAUDE.md`, then `docs/style/ste-profile.md`.
2. Run `pnpm install` in `hermes-sdk-lab/`, then `pnpm typecheck` to type-check every package.
3. Run `pnpm test` in package 08 to see the loop proven offline.
4. Open lesson 0011 and `07-tool-loop/src/trace.ts` side by side.
5. Run `pnpm gate` in package 16 to see the regression gate pass against the frozen baseline.

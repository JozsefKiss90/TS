# Graph Report - TS  (2026-12-11)

## Corpus Check
- 258 files · ~191,824 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1678 nodes · 3828 edges · 109 communities (88 shown, 21 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 30 edges (avg confidence: 0.85)
- Token cost: unavailable — the subagent harness did not expose actual token usage.

## Community Hubs (Navigation)
- Workflow Handlers and Tracing
- Provider Neutral Model Gateway
- Workflow Admission and Walking
- Benchmark CLI and Pricing
- TaskSpec Gateway Admission
- Atomic Artifact Landing
- Offline Adapter Replay
- Repeated Trial Reliability
- Tool Loop Gateway Contracts
- Workflow Resume Integration
- Control Plane Lesson Concepts
- Traced Workflow Lab Concepts
- Benchmark Regression Gates
- LangGraph Job Execution
- Golden Task Grading
- Bounded Tool Loop Execution
- Grounded Evidence Loop Tests
- Workflow CLI Scenarios
- Knowledge Graph Evidence Server
- Live Baseline Promotion
- Spec Derived Graph Dispatch
- Checkpoint and Approval Queue
- Evidence Loop Package Dependencies
- Mock Messages HTTP Server
- Graph Evidence Package Dependencies
- Evidence Fixture Validation
- OpenTelemetry Package Dependencies
- Telemetry Export and Transport
- Adapter Test Package Dependencies
- Knowledge Export Translation
- Orchestration Package Dependencies
- Benchmark Package Dependencies
- Fake and Seeded Gateways
- Evidence Trace Story
- TaskSpec and Resume Validation
- Trace Derived Cost Reporting
- GPU Usage Measurement
- Local Model Profile Verification
- Execution Trace Event Schema
- Evidence Schema and Client
- Context Pack Admission
- Workflow Package Dependencies
- Reliability Package Dependencies
- Tool Loop Package Dependencies
- Trace to Telemetry Export
- Local Gateway Package Dependencies
- Shared TypeScript Compiler Options
- Gateway Package Dependencies
- TaskSpec Package Dependencies
- OpenAI Compatible Gateway
- MCP Server Package Dependencies
- Gateway Streaming Replay Tests
- Live Model Trial Recording
- Recorded Workflow Fixtures
- Workspace Tooling Dependencies
- SDK Client Package Dependencies
- Streaming Package Dependencies
- Streaming and Cancellation Concepts
- Validation Package Dependencies
- Boundary Validation Demonstrations
- Admission and Gateway Concepts
- Offline Loop and Live Gates
- Telemetry Span Readback
- LangGraph Engine Evaluation
- Telemetry Export Evaluation
- Raw HTTP and SDK Labs
- Runtime Boundary Validation
- Cost Report CLI Options
- HTTP Wire Exchange Recording
- Provenance and Protocol Testing
- Run Artifact Lesson Concepts
- MCP Graph Tool Server
- Evidence and Workflow Lab Ports
- API Wire Contract Concepts
- Golden Task Grading Concepts
- Repeated Trials and Promotion
- Raw HTTP Package Scripts
- Gateway Boundary Failure Translation
- Frozen Benchmark Regression Concepts
- Shared Compiler Configuration Inheritance
- Streaming SDK Demonstrations
- Evidence Search Implementations
- LangGraph Orchestration Internals
- SDK Declaration and Transport
- Run Cost Attribution Concepts
- MCP Protocol Lifecycle Concepts
- Interpreter Test Module Swapping
- Raw HTTP Request Client
- Tool Loop Lesson Concepts
- MCP Tool Resource Concepts
- TaskSpec Graph Pruning
- PNPM Workspace Configuration
- SDK Client Compiler Configuration
- Streaming Compiler Configuration
- Validation Compiler Configuration
- Gateway Compiler Configuration
- TaskSpec Compiler Configuration
- Tool Loop Compiler Configuration
- Adapter Compiler Configuration
- MCP Server Compiler Configuration
- Graph Evidence Compiler Configuration
- Evidence Loop Compiler Configuration
- Workflow Compiler Configuration
- Orchestration Compiler Configuration
- Reliability Compiler Configuration
- Telemetry Adoption Decision
- Telemetry Compiler Configuration
- Local Gateway Compiler Configuration
- Fetch Replay Capstone

## God Nodes (most connected - your core abstractions)
1. `FakeModelGateway` - 38 edges
2. `runTask()` - 37 edges
3. `TraceEvent` - 35 edges
4. `admitTaskSpec()` - 33 edges
5. `formatIssues()` - 27 edges
6. `parseTrace()` - 26 edges
7. `ModelGateway` - 25 edges
8. `GatewayResult` - 24 edges
9. `spec()` - 21 edges
10. `walk()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `Recorded bundle replay through a fake graph` --references--> `FakeKnowledgeGraph`  [EXTRACTED]
  lessons/0015-test-it-without-an-llm.html → hermes-sdk-lab/10-graph-evidence/src/fake-graph.ts
- `KnowledgeGraph export and output boundaries` --references--> `KnowledgeGraph`  [EXTRACTED]
  lessons/0014-evidence-with-provenance.html → hermes-sdk-lab/10-graph-evidence/src/graph-port.ts
- `Append-only trace through TracePort` --references--> `TracePort`  [EXTRACTED]
  lessons/0011-the-trace-is-what-happened.html → hermes-sdk-lab/07-tool-loop/src/trace.ts
- `W3C PROV-DM provenance` --references--> `EvidenceBundleSchema`  [EXTRACTED]
  lessons/0014-evidence-with-provenance.html → hermes-sdk-lab/10-graph-evidence/src/evidence.ts
- `EvidencePort before planning` --references--> `EvidencePort`  [EXTRACTED]
  lessons/0016-evidence-enters-the-loop.html → hermes-sdk-lab/11-evidence-in-the-loop/src/context-pack.ts

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Workflow policy, trace history and checkpoint state are distinct records** — hermes_sdk_lab_12_workflow_graph_readme_workflow_graph, hermes_sdk_lab_07_tool_loop_readme_trace_record, hermes_sdk_lab_12_workflow_graph_readme_checkpoint_resume [EXTRACTED 1.00]
- **Golden evaluation runs the loop, lands outputs, then grades independent records** — hermes_sdk_lab_12_workflow_graph_readme_graph_interpreter, hermes_sdk_lab_14_reliability_readme_atomic_artifact_landing, hermes_sdk_lab_16_benchmark_readme_golden_graders, hermes_sdk_lab_07_tool_loop_readme_trace_record [EXTRACTED 1.00]
- **Live promotion requires frozen benchmark, pinned profile, measured series and accepted policy** — hermes_sdk_lab_16_benchmark_readme_frozen_regression_gate, hermes_sdk_lab_17_local_gateway_readme_pinned_model_profile, hermes_sdk_lab_17_local_gateway_readme_live_series_recordings, hermes_sdk_lab_16_benchmark_readme_live_promotion_pending [EXTRACTED 1.00]

## Communities (109 total, 21 thin omitted)

### Community 0 - "Workflow Handlers and Tracing"
Cohesion: 0.07
Nodes (40): ApprovalPort, ToolSpec, AdmittedPack, TraceEvent, armBounds(), asOutcome(), Bounds, drive() (+32 more)

### Community 1 - "Provider Neutral Model Gateway"
Cohesion: 0.07
Nodes (26): AnthropicModelGateway, classifyFailure(), STOP_MAP, WireReplySchema, FakeModelGateway, GatewayFailure, GatewayResult, ModelCall (+18 more)

### Community 2 - "Workflow Admission and Walking"
Cohesion: 0.06
Nodes (35): EdgeAnswer, Guard, nodeFor(), Walk, AdmittedWorkflowGraphSchema, admitWorkflowGraph(), citesDeclaredGuard, Edge (+27 more)

### Community 3 - "Benchmark CLI and Pricing"
Cohesion: 0.07
Nodes (35): DEFAULT_MODEL, PricedModel, PRICES, DefectName, DEFECTS, isDefect(), dropsThePackAfter(), LEAK_LIMIT (+27 more)

### Community 4 - "TaskSpec Gateway Admission"
Cohesion: 0.09
Nodes (29): AnthropicModelGateway, classifyFailure(), STOP_MAP, WireReplySchema, FakeModelGateway, GatewayFailure, GatewayResult, ModelCall (+21 more)

### Community 5 - "Atomic Artifact Landing"
Cohesion: 0.11
Nodes (31): admitArtifact(), ARTIFACT_FILE, ArtifactAdmission, ArtifactSchema, buildArtifact(), BuiltArtifact, COST_FILE, Count (+23 more)

### Community 6 - "Offline Adapter Replay"
Cohesion: 0.10
Nodes (24): client, AnthropicModelGateway, client(), FIXTURE_DIR, KEPT_RESPONSE_HEADERS, main(), Pair, RECORDED_AT (+16 more)

### Community 7 - "Repeated Trial Reliability"
Cohesion: 0.10
Nodes (32): fixtureFromTrace(), variantsOf(), variantsFor(), admitTrialScorecard(), Count, args, find(), loaded (+24 more)

### Community 8 - "Tool Loop Gateway Contracts"
Cohesion: 0.09
Nodes (25): classifyFailure(), STOP_MAP, TextBlock, toMessages(), ToolUseBlock, WireReplySchema, GateDecision, gateToolCall() (+17 more)

### Community 9 - "Workflow Resume Integration"
Cohesion: 0.11
Nodes (23): JobReport, admitCheckpoint(), jobLifecycleGuards, done, wantsTool, approved, graph, GRAPH_PATH (+15 more)

### Community 10 - "Control Plane Lesson Concepts"
Cohesion: 0.06
Nodes (14): Lab 07-tool-loop, parts D–F, Bounds and Termination, Lab 07-tool-loop, parts G–I, Approval Gates and Permissions, Lab 07-tool-loop, parts J–L, The Trace Is What Happened, Lab 11-evidence-in-the-loop, Evidence Enters the Loop (+6 more)

### Community 11 - "Traced Workflow Lab Concepts"
Cohesion: 0.06
Nodes (22): Spec-driven call cap, cost ceiling and deadline, TracePort JSONL record and trace-based resume, evidence_used records snapshot on each resumed run, Checkpoint state versus trace-based resume, Recorded-trace legality walker, Admitted workflow graph: nodes, edges and guards, ADR 0001 — Skip LangGraph.js, keep the port, Lab 13 — LangGraph evaluation and spec-derived graph (+14 more)

### Community 12 - "Benchmark Regression Gates"
Cohesion: 0.12
Nodes (29): RunNameSchema, ModelPrice, admitBaseline(), Baseline, baselineFrom(), BaselineSchema, benchmarkHash(), HashSchema (+21 more)

### Community 13 - "LangGraph Job Execution"
Cohesion: 0.15
Nodes (29): TracePort, jobLifecycleHandlers, JobResult, JobState, answerOnThread(), frameworkCheckpoints(), startOnThread(), ThreadOptions (+21 more)

### Community 14 - "Golden Task Grading"
Cohesion: 0.10
Nodes (24): ADR-0009, Artifact, admitGoldenTasks(), GoldenAdmission, GoldenTask, GoldenTaskSchema, GRADER_NAMES, GraderName (+16 more)

### Community 15 - "Bounded Tool Loop Execution"
Cohesion: 0.22
Nodes (26): fileTrace(), liveGateway(), main(), partA_oneToolCallAnswered(), partB_theLoopWithAFake(), partC_aJobThatPermitsNoTools(), partD_theCallCap(), partE_theBudget() (+18 more)

### Community 16 - "Grounded Evidence Loop Tests"
Cohesion: 0.13
Nodes (14): item(), assembleContextPack(), EvidencePort, McpEvidenceAdapter, SERVER_CWD, BASE, spec(), answered (+6 more)

### Community 17 - "Workflow CLI Scenarios"
Cohesion: 0.20
Nodes (27): resumeJob(), startJob(), loadGraph(), appendingTrace(), auditSpec(), CHECKPOINT_DIR, describe(), fileCheckpoint() (+19 more)

### Community 18 - "Knowledge Graph Evidence Server"
Cohesion: 0.14
Nodes (14): buildServer(), EvidenceItem, Entry, JsonExportAdapter, Clock, FAKE_CLOCK(), FakeKnowledgeGraph, KnowledgeGraph (+6 more)

### Community 19 - "Live Baseline Promotion"
Cohesion: 0.15
Nodes (20): ADR-0005, AdrRefSchema, GraderNameSchema, failures(), gate(), LiveBaseline, LiveBaselineSchema, LiveSeries (+12 more)

### Community 20 - "Spec Derived Graph Dispatch"
Cohesion: 0.13
Nodes (20): TaskSpec, WorkflowGraph, dispatch(), Cut, graphForSpec(), JobGraph, requireJobGraph(), Rule (+12 more)

### Community 21 - "Checkpoint and Approval Queue"
Cohesion: 0.13
Nodes (19): CheckpointAdmission, CheckpointSchema, JobCheckpoint, Name, initialState(), JobStateSchema, ReplySchema, ToolCallSchema (+11 more)

### Community 22 - "Evidence Loop Package Dependencies"
Cohesion: 0.11
Nodes (22): dependencies, @anthropic-ai/sdk@^0.113.0, @modelcontextprotocol/client@2.0.0, @modelcontextprotocol/server@2.0.0, zod@4.4.3, devDependencies, vitest@3.2.7, @anthropic-ai/sdk (+14 more)

### Community 23 - "Mock Messages HTTP Server"
Cohesion: 0.19
Nodes (20): carriesToolResult(), chunkText(), delay(), fixture, handle(), here, inventToolInput(), isRecord() (+12 more)

### Community 24 - "Graph Evidence Package Dependencies"
Cohesion: 0.11
Nodes (21): dependencies, @modelcontextprotocol/client@2.0.0, @modelcontextprotocol/server@2.0.0, zod@4.4.3, devDependencies, vitest@3.2.7, @modelcontextprotocol/client, @modelcontextprotocol/server (+13 more)

### Community 25 - "Evidence Fixture Validation"
Cohesion: 0.14
Nodes (14): EvidenceBundleSchema, loadFixture(), parseFixture(), RecordedCall, RecordedCallSchema, CALLS, client, [clientSide, serverSide] (+6 more)

### Community 26 - "OpenTelemetry Package Dependencies"
Cohesion: 0.12
Nodes (20): dependencies, @opentelemetry/api@1.9.1, @opentelemetry/otlp-transformer@0.223.0, @opentelemetry/resources@2.12.0, @opentelemetry/sdk-trace@2.12.0, devDependencies, vitest@3.2.7, vitest (+12 more)

### Community 27 - "Telemetry Export and Transport"
Cohesion: 0.16
Nodes (12): args, LAB_12_SRC, otlpAt, inMemoryTelemetry(), otlpBody(), otlpJson(), SCOPE, SERVICE (+4 more)

### Community 28 - "Adapter Test Package Dependencies"
Cohesion: 0.13
Nodes (17): dependencies, @anthropic-ai/sdk@^0.113.0, zod@4.4.3, devDependencies, vitest@^3.2.0, @anthropic-ai/sdk, vitest, zod (+9 more)

### Community 29 - "Knowledge Export Translation"
Cohesion: 0.14
Nodes (14): ConfidenceSchema, Source, Clock, ExportRow, ExportRowSchema, ExportSchema, GraphExport, loadExport() (+6 more)

### Community 30 - "Orchestration Package Dependencies"
Cohesion: 0.13
Nodes (17): dependencies, @langchain/core@1.2.17, @langchain/langgraph@1.4.21, zod@4.4.3, devDependencies, vitest@3.2.7, vitest, zod (+9 more)

### Community 31 - "Benchmark Package Dependencies"
Cohesion: 0.12
Nodes (17): dependencies, zod@4.4.3, devDependencies, vitest@3.2.7, vitest, zod, name, private (+9 more)

### Community 32 - "Fake and Seeded Gateways"
Cohesion: 0.25
Nodes (8): FakeModelGateway, GatewayResult, ModelCall, SlowFakeGateway, draw(), pickVariant(), SeededFakeGateway, Variant

### Community 33 - "Evidence Trace Story"
Cohesion: 0.22
Nodes (13): parseTrace(), describe(), printTraceStory(), assembleOverStdio(), fileTrace(), liveGateway(), part, partA_assembleThePack() (+5 more)

### Community 34 - "TaskSpec and Resume Validation"
Cohesion: 0.12
Nodes (11): Admission, TaskSpecInput, TaskSpecSchema, ADR-0015, rebuildResumePoint(), asksForHealth, asksForWriteback, done (+3 more)

### Community 35 - "Trace Derived Cost Reporting"
Cohesion: 0.15
Nodes (15): ALERT_SHARE, CHARS_PER_TOKEN, CostReport, CostReportResult, Counted, ModelSpan, Of, OpenGate (+7 more)

### Community 36 - "GPU Usage Measurement"
Cohesion: 0.17
Nodes (10): GpuMeasurement, sampledGpuMeter(), sysfsGpuMeter(), CallSchema, Count, RecordedCall, RecordedCallSchema, RecordingSchema (+2 more)

### Community 37 - "Local Model Profile Verification"
Cohesion: 0.25
Nodes (7): ModelProfile, ModelProfileSchema, Sha256Schema, localEndpoint(), verifyLocalServer(), profile, props

### Community 38 - "Execution Trace Event Schema"
Cohesion: 0.13
Nodes (12): Approval, at, CallStarted, EvidenceUsed, Gate, JobEnded, JobStarted, Reply (+4 more)

### Community 39 - "Evidence Schema and Client"
Cohesion: 0.15
Nodes (11): client, ms, started, transport, ActivitySchema, Confidence, EvidenceItemSchema, Provenance (+3 more)

### Community 40 - "Context Pack Admission"
Cohesion: 0.17
Nodes (11): admitContextPack(), ContextPack, ContextPackSchema, PackAdmission, packForDispatch(), packHeader(), PackQuery, PackQuerySchema (+3 more)

### Community 41 - "Workflow Package Dependencies"
Cohesion: 0.15
Nodes (14): dependencies, zod@4.4.3, devDependencies, vitest@3.2.7, vitest, zod, name, private (+6 more)

### Community 42 - "Reliability Package Dependencies"
Cohesion: 0.15
Nodes (14): dependencies, zod@4.4.3, devDependencies, vitest@3.2.7, vitest, zod, name, private (+6 more)

### Community 43 - "Tool Loop Package Dependencies"
Cohesion: 0.16
Nodes (13): dependencies, @anthropic-ai/sdk@^0.113.0, zod@4.4.3, @anthropic-ai/sdk, zod, name, private, scripts (+5 more)

### Community 44 - "Trace to Telemetry Export"
Cohesion: 0.23
Nodes (11): costReport(), report(), GEN_AI, HERMES, PROVIDER, WORKFLOW_NAME, emitModel(), emitTool() (+3 more)

### Community 45 - "Local Gateway Package Dependencies"
Cohesion: 0.16
Nodes (13): dependencies, zod@4.4.3, devDependencies, vitest@3.2.7, vitest, zod, name, private (+5 more)

### Community 46 - "Shared TypeScript Compiler Options"
Cohesion: 0.14
Nodes (14): compilerOptions, exactOptionalPropertyTypes, isolatedModules, lib, module, moduleDetection, noEmit, noUncheckedIndexedAccess (+6 more)

### Community 47 - "Gateway Package Dependencies"
Cohesion: 0.18
Nodes (12): dependencies, @anthropic-ai/sdk@^0.113.0, zod@4.4.3, @anthropic-ai/sdk, zod, name, private, scripts (+4 more)

### Community 48 - "TaskSpec Package Dependencies"
Cohesion: 0.18
Nodes (12): dependencies, @anthropic-ai/sdk@^0.113.0, zod@4.4.3, @anthropic-ai/sdk, zod, name, private, scripts (+4 more)

### Community 49 - "OpenAI Compatible Gateway"
Cohesion: 0.19
Nodes (11): CallProgress, Chunk, Count, FunctionCall, OpenAICompatGateway, parseReply(), Reply, Stop (+3 more)

### Community 50 - "MCP Server Package Dependencies"
Cohesion: 0.18
Nodes (12): dependencies, @modelcontextprotocol/server@2.0.0, zod@4.4.3, @modelcontextprotocol/server, zod, name, private, scripts (+4 more)

### Community 51 - "Gateway Streaming Replay Tests"
Cohesion: 0.18
Nodes (8): ReplayGateway, call, chunk(), profile, sse(), start(), tool, usage

### Community 52 - "Live Model Trial Recording"
Cohesion: 0.29
Nodes (6): ModelGateway, GpuMeter, BENCHMARK_V1_HASH, runLiveTrials(), profileHash(), RecordingGateway

### Community 53 - "Recorded Workflow Fixtures"
Cohesion: 0.35
Nodes (7): GROUNDED_RECORDING, readRecording(), recordingName(), RECORDINGS, graph, recording(), RECORDINGS

### Community 54 - "Workspace Tooling Dependencies"
Cohesion: 0.21
Nodes (11): devDependencies, tsx@^4.19.0, @types/node@^22.13.0, typescript@^5.7.0, name, private, scripts, typecheck (+3 more)

### Community 55 - "SDK Client Package Dependencies"
Cohesion: 0.20
Nodes (10): dependencies, @anthropic-ai/sdk@^0.113.0, @anthropic-ai/sdk, name, private, scripts, mock, request (+2 more)

### Community 56 - "Streaming Package Dependencies"
Cohesion: 0.20
Nodes (10): dependencies, @anthropic-ai/sdk@^0.113.0, @anthropic-ai/sdk, name, private, scripts, mock, request (+2 more)

### Community 57 - "Streaming and Cancellation Concepts"
Cohesion: 0.18
Nodes (9): Lab 03 — Streaming and cancellation, MessageStream assembly and request identity, Partial Message after abort, SSE event sequence and filtered ping, Raw async event iterator, Delta as an incremental message patch, Lesson 0004 — The Response Becomes a Process, MessageStream helper and stream-owned request ID (+1 more)

### Community 58 - "Validation Package Dependencies"
Cohesion: 0.20
Nodes (10): dependencies, zod@4.4.3, zod, name, private, scripts, mock, request (+2 more)

### Community 59 - "Boundary Validation Demonstrations"
Cohesion: 0.31
Nodes (10): fetchMessageBody(), isRecord(), main(), Message, MessageResponse, MessageSchema, partA_theAssertion(), partB_theParse() (+2 more)

### Community 60 - "Admission and Gateway Concepts"
Cohesion: 0.18
Nodes (7): Lessons 0006, 0006a and 0006b — gateway, architecture and control plane, Lab 05 — SDK behind a Hermes-owned port, Cross-field maxTokens ceiling refinement, Lab 06 — No spec, no dispatch, Lesson 0007 — The TaskSpec Is a Contract, Schema defaults and input/output types, Context Pack admission and EvidencePort

### Community 61 - "Offline Loop and Live Gates"
Cohesion: 0.20
Nodes (6): Lab 07 — Bounded, gated and traced tool loop, Lessons 0008–0011 — tool use, bounds, approval and trace, Tool requests, validated arguments and tool_use_id pairing, Lab 08 — Whole loop offline by construction, Lesson 0012 — Offline by Construction, Lab 17 — Local gateway infrastructure, no shipped lesson 0028

### Community 62 - "Telemetry Span Readback"
Cohesion: 0.42
Nodes (9): alertFrom(), Attrs, modelSpan(), num(), optNum(), readBack(), ReadBackResult, toMs() (+1 more)

### Community 63 - "LangGraph Engine Evaluation"
Cohesion: 0.20
Nodes (6): LangGraph checkpointer and thread, Lab 13 — 13-graph-orchestration/README.md, LangGraph.js, Lesson 0020 — LangGraph.js, Evaluated, Lab 13 — 13-graph-orchestration/README.md, Lesson 0021 — The Spec Decides the Graph

### Community 64 - "Telemetry Export Evaluation"
Cohesion: 0.20
Nodes (8): Lab 14 — 14-reliability/README.md, Lesson 0022 — What the Run Cost, SimpleSpanProcessor and InMemorySpanExporter, Lab 15 — 15-opentelemetry/README.md, Lesson 0023 — OpenTelemetry, Evaluated, OpenTelemetry JS, OTLP export format, TracerProvider and Tracer

### Community 65 - "Raw HTTP and SDK Labs"
Cohesion: 0.22
Nodes (8): Raw HTTP cancellation experiment, Lab 01 — Raw HTTP against a mock, Mock Messages API, Scripted 429 and retry-after, Compile-time request checks, Lab 02 — Official SDK against the same mock, SDK retry, timeout and user-abort behavior, Configurable base URL

### Community 66 - "Runtime Boundary Validation"
Cohesion: 0.22
Nodes (4): Lab 04 — Checked boundary parse, JSON boundary between serialized bytes and typed code, Lesson 0005 — Validate the Boundary, Zod schema as runtime shape value

### Community 67 - "Cost Report CLI Options"
Cohesion: 0.24
Nodes (8): argAfter(), args, ARTIFACTS, file, LAB_12_SRC, usage(), valueAfter(), isPricedModel()

### Community 68 - "HTTP Wire Exchange Recording"
Cohesion: 0.27
Nodes (6): apiKey, [confirm, profilePath, output], profile, taskFile, recordingFetch(), WireExchange

### Community 69 - "Provenance and Protocol Testing"
Cohesion: 0.20
Nodes (4): Lab 10-graph-evidence, Evidence With Provenance, Lab 10-graph-evidence, scripted client and fixtures, Test It Without an LLM

### Community 70 - "Run Artifact Lesson Concepts"
Cohesion: 0.20
Nodes (6): Run artifact folder, Lab 14 — 14-reliability/README.md, Lesson 0024 — Landing the Outputs, Failed artifact with partial output, Lab 16 — 16-benchmark/README.md, Lesson 0025 — Golden Tasks

### Community 71 - "MCP Graph Tool Server"
Cohesion: 0.31
Nodes (6): findNode(), GRAPH, GraphNode, searchNodes(), server, transport

### Community 72 - "Evidence and Workflow Lab Ports"
Cohesion: 0.22
Nodes (8): MCP outputSchema plus client-side evidence parse, Lab 10 — Evidence with provenance, tested without an LLM, Lessons 0014–0015 — provenance and model-free evidence tests, W3C PROV-DM evidence and confirmed two-source refinement, Lab 11 — Evidence enters the loop, Lesson 0016 — Evidence Enters the Loop, Lab 12 — Workflow graph, interpreter and parked jobs, Lessons 0017–0019 — state graphs, execution and interruption

### Community 73 - "API Wire Contract Concepts"
Cohesion: 0.22
Nodes (7): API rules on the wire, Lesson 0001 — Trace One Request Through an API and a TypeScript SDK, Six model-call responsibilities, HTTP status plus JSON error envelope, Lesson 0002 — Run the Raw Request, Against a Mock, Lockfile exact dependency resolution, Strict compiler configuration and NodeNext ES modules

### Community 74 - "Golden Task Grading Concepts"
Cohesion: 0.25
Nodes (3): Golden task, Artifact-and-trace grader, Golden-task scorecard

### Community 75 - "Repeated Trials and Promotion"
Cohesion: 0.25
Nodes (7): Lab 16 — 16-benchmark/README.md, Lesson 0026 — Many Runs, One Verdict, pass@k best-of-k success, Pass rate, τ-bench — Yao et al., arXiv 2406.12045, Trial: one graded run of one task, drops-the-pack-after-200 state-leak defect

### Community 76 - "Raw HTTP Package Scripts"
Cohesion: 0.25
Nodes (7): name, private, scripts, mock, request, typecheck, type

### Community 77 - "Gateway Boundary Failure Translation"
Cohesion: 0.25
Nodes (5): Healthy HTTP 200 with drifted body, Phantom 1142-token budget breach, Zod safeParse with issue paths, Provider failures translated into domain data, Fake gateway records domain requests offline

### Community 78 - "Frozen Benchmark Regression Concepts"
Cohesion: 0.36
Nodes (4): Committed baseline scorecard, benchmark-v1 frozen benchmark, Lab 16 — 16-benchmark/README.md, Lesson 0027 — The Regression Gate

### Community 79 - "Shared Compiler Configuration Inheritance"
Cohesion: 0.29
Nodes (4): extends, include, extends, include

### Community 80 - "Streaming SDK Demonstrations"
Cohesion: 0.43
Nodes (6): client, main(), params, partA_rawEvents(), partB_helper(), partC_abortMidStream()

### Community 82 - "LangGraph Orchestration Internals"
Cohesion: 0.52
Nodes (3): orchestrate(), config(), outcome()

### Community 83 - "SDK Declaration and Transport"
Cohesion: 0.29
Nodes (5): API client construction is configuration, Lesson 0003 — The SDK Absorbs the Six Responsibilities, Request params versus per-call transport options, Retried timeout versus unretried user cancellation, Typed errors, retry-after and exponential backoff

### Community 84 - "Run Cost Attribution Concepts"
Cohesion: 0.29
Nodes (3): Model span, Context Pack token share, Tool span and heldMs

### Community 85 - "MCP Protocol Lifecycle Concepts"
Cohesion: 0.33
Nodes (4): MCP initialize, notification and JSON-RPC response IDs, Lab 09 — Minimal MCP server anatomy, Lesson 0013 — MCP Anatomy, MCP tool, static resource and resource template

### Community 86 - "Interpreter Test Module Swapping"
Cohesion: 0.33
Nodes (4): here, LAB_12_INTERPRETER, RUNNER, swapTheInterpreter()

### Community 91 - "PNPM Workspace Configuration"
Cohesion: 0.50
Nodes (3): allowBuilds, esbuild, packages

### Community 105 - "Telemetry Adoption Decision"
Cohesion: 0.67
Nodes (3): ADR 0002 — Adopt OTLP export, keep trace as record, Lab 15 — OpenTelemetry evaluated, Lesson 0023 — OpenTelemetry Evaluated

## Knowledge Gaps
- **74 isolated node(s):** `ADR-0015`, `ADR-0015`, `ADR-0009`, `ADR-0005`, `Scripted 429 and retry-after` (+69 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 655 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TracePort` connect `LangGraph Job Execution` to `Workflow Handlers and Tracing`, `Evidence Trace Story`, `TaskSpec and Resume Validation`, `GPU Usage Measurement`, `Atomic Artifact Landing`, `Offline Adapter Replay`, `Execution Trace Event Schema`, `Tool Loop Gateway Contracts`, `Workflow Resume Integration`, `Control Plane Lesson Concepts`, `Bounded Tool Loop Execution`, `Grounded Evidence Loop Tests`, `Workflow CLI Scenarios`, `Live Model Trial Recording`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **What connects `ADR-0015`, `ADR-0015`, `ADR-0009` to the rest of the system?**
  _74 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Workflow Handlers and Tracing` be split into smaller, more focused modules?**
  _Cohesion score 0.07012987012987013 - nodes in this community are weakly interconnected._
- **Should `Provider Neutral Model Gateway` be split into smaller, more focused modules?**
  _Cohesion score 0.07446808510638298 - nodes in this community are weakly interconnected._
- **Should `Workflow Admission and Walking` be split into smaller, more focused modules?**
  _Cohesion score 0.058279370952821465 - nodes in this community are weakly interconnected._
- **Should `Benchmark CLI and Pricing` be split into smaller, more focused modules?**
  _Cohesion score 0.07171717171717172 - nodes in this community are weakly interconnected._
- **Should `TaskSpec Gateway Admission` be split into smaller, more focused modules?**
  _Cohesion score 0.09302325581395349 - nodes in this community are weakly interconnected._

## Scope and limitations

This graph covers lessons 0001–0027, including 0006a/0006b, and hermes-sdk-lab.
It describes the working tree at extraction time, including uncommitted lab changes.
The course knowledge graph is an index, not a merger of runtime knowledge,
workflow, and execution-trace graphs.

`graphify-out/` was written into the working tree. Unless already ignored, it will
appear in `git status`; ignore it or commit only the outputs your team should share.

Token counts are recorded only when the agent harness supplies usage; zero values
must not be interpreted as free semantic extraction. See cost.json for availability.
Seven code files yielded no AST symbols; this does not prove they contain no behavior.
Full read-only health diagnostics are in `.graphify_health.json`; simple undirected
graphs collapse multiple relations between the same endpoints.
Health warning: 114 undirected same-endpoint relationships collapse; no dangling
or missing endpoints and no self-loops were detected.

The CLI benchmark estimates 75.1× fewer tokens per query (1,489 average versus
111,866 naive). Its 83,900-word baseline differs from detection's 191,824 words;
this is a heuristic context-size comparison, not measured billing or accuracy.

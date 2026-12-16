# LangGraph and Graph Orchestration {#langgraph-orchestration}

LangGraph is an evaluated replacement for traversal, not the chosen owner of the job. **Keep the native interpreter and the `runGraph` port.** Lab 13 remains a working evaluation harness. The workflow rules, trace, checkpoint file, and approval queue stay application-owned.[](source:adr)

- Both engines consult the same admitted workflow graph, guards, and handlers.[](source:native)[](source:runner)
- TaskSpec-derived graphs remove forbidden paths before execution; this does not require LangGraph.[](source:derive)[](source:dispatch)
- Hermes file resume and LangGraph thread resume are different protocols, with different stored state.[](source:lesson20)
- Durable framework storage and multi-worker execution remain unevaluated extension points, not delivered capabilities.[](source:limits)[](source:adr-future)

@answer scope="Lessons 0017–0021 · labs 12–13 · HEAD-pinned evidence"
@meta locale=en quality_profile=showcase style=editorial repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source adr title="ADR 0001: accepted Skip decision and retained engine port" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=20:58
@source adr-future title="ADR 0001: explicit re-evaluation triggers" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=60:66
@source native title="Native interpreter: handlers, park, guarded move, checkpoint" path=hermes-sdk-lab/12-workflow-graph/src/interpreter.ts lines=85:131
@source runner title="LangGraph builder: arrival saves, handlers, interrupt, guarded routing" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=125:189
@source port title="LangGraph runGraph port: a fresh thread per call" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=234:244
@source command title="Thread resume: paused-thread check and Command invocation" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=216:230
@source shape title="WorkflowGraph: strict shape and four admission refinements" path=hermes-sdk-lab/12-workflow-graph/src/workflow-graph.ts lines=35:119
@source derive title="TaskSpec graph cuts and graph re-admission" path=hermes-sdk-lab/13-graph-orchestration/src/graph-for-spec.ts lines=65:130
@source dispatch title="One TaskSpec feeds graph derivation and execution" path=hermes-sdk-lab/13-graph-orchestration/src/dispatch.ts lines=15:22
@source handlers title="Application handlers: approval parking, verdict recording, tool execution" path=hermes-sdk-lab/12-workflow-graph/src/handlers.ts lines=331:447
@source drive title="Job wiring: start, resume, trace port, runGraph, terminal report" path=hermes-sdk-lab/12-workflow-graph/src/handlers.ts lines=479:570
@source guards title="Six pure event-based guard implementations" path=hermes-sdk-lab/12-workflow-graph/src/guards.ts lines=16:34
@source walker title="Committed walker: shared edge check and post-run replay" path=hermes-sdk-lab/12-workflow-graph/src/walker.ts lines=65:149
@source checkpoint title="Checkpoint admission: job, step, node, JobState; no event history" path=hermes-sdk-lab/12-workflow-graph/src/checkpoint.ts lines=1:43
@source files title="File checkpoint: replace latest state; parse on read" path=hermes-sdk-lab/12-workflow-graph/src/main.ts lines=170:188
@source trace title="Cross-process trace sink appends events" path=hermes-sdk-lab/12-workflow-graph/src/main.ts lines=330:339
@source queue title="Approval queue is a filter; answerParked returns updated state" path=hermes-sdk-lab/12-workflow-graph/src/queue.ts lines=18:49
@source file-resume title="CLI verdict persistence and resume from file" path=hermes-sdk-lab/12-workflow-graph/src/main.ts lines=426:476
@source thread title="Framework thread wiring: verdict schema, shared saver, start and answer" path=hermes-sdk-lab/13-graph-orchestration/src/job-thread.ts lines=28:98
@source swap title="Vitest swaps interpreter imports for the LangGraph runner" path=hermes-sdk-lab/13-graph-orchestration/vitest.config.ts lines=18:39
@source port-test title="Tests prove module substitution and actual framework execution" path=hermes-sdk-lab/13-graph-orchestration/tests/port.test.ts lines=20:33
@source resume-test title="Thread resume tests: waiting records, completion, duplicate arrival save" path=hermes-sdk-lab/13-graph-orchestration/tests/native-resume.test.ts lines=48:125
@source limits title="Lab 13: MemorySaver and replay limitations; no durable saver tested" path=hermes-sdk-lab/13-graph-orchestration/README.md lines=137:153
@source rule-limits title="Spec-derived graph rules depend on handler behavior" path=hermes-sdk-lab/13-graph-orchestration/README.md lines=256:263
@source historical title="Historical evaluation measurements, 2026-10-30" path=hermes-sdk-lab/13-graph-orchestration/README.md lines=192:198
@source lesson17 title="0017: graph admission, walker, and knowledge/workflow distinction" path=lessons/0017-thinking-in-state-graphs.html lines=91:228
@source lesson18 title="0018: execution and checkpoint-versus-trace crash semantics" path=lessons/0018-the-loop-walks-the-graph.html lines=87:155
@source lesson19 title="0019: process-free parking, derived queue, and verdict resume" path=lessons/0019-interruption-is-a-state.html lines=29:170
@source lesson20 title="0020: traversal substitution and the two resume protocols" path=lessons/0020-langgraph-js-evaluated.html lines=127:205
@source lesson21 title="0021: spec-derived execution and the Skip decision" path=lessons/0021-the-spec-decides-the-graph.html lines=138:205

## What changes when the engine changes? {#engine-comparison}

This is an application-level component map, not a deployment diagram. The two engine branches are alternatives, not concurrent execution. The native branch is retained; the LangGraph branch runs in lab 13's evaluation.[](source:adr)

@architecture id=engine-map title="Same job policy and handlers, two traversal engines"
| role frontend | Application-owned policy and port |
| role backend | Retained application implementation |
| role external | Evaluation-only framework implementation |
| role database | Stored state |
| policy | Admitted job graph | frontend | source:derive |
| engine-port | runGraph port | frontend | source:port |
| native-engine | Native interpreter | backend | source:native |
| framework-engine | LangGraph StateGraph | external | source:runner |
| shared-handlers | Shared job handlers | backend | source:handlers |
| edge-check | Shared edge guards | backend | source:guards |
| job-checkpoint | Hermes checkpoint | database | source:files |
| framework-saver | Framework MemorySaver | external | source:runner |
| policy > engine-port | input |
| engine-port > native-engine | retained |
| engine-port > framework-engine | test swap | dashed |
| native-engine > shared-handlers | invokes |
| framework-engine > shared-handlers | invokes |
| native-engine > edge-check | before move |
| framework-engine > edge-check | router |
| native-engine > job-checkpoint | accepted move |
| framework-engine > job-checkpoint | on arrival |
| framework-engine > framework-saver | thread state | dashed |

The native interpreter runs a handler, checks its proposed move, then saves the accepted position. A terminal ends execution without another handler.[](source:native)

LangGraph creates one framework node per workflow node. Its conditional router calls `findOpenEdge`; the destination node advances the position and saves the Hermes checkpoint on arrival. It does not replace the policy or guard logic.[](source:runner)

Handlers record trace events and perform the work before proposing a destination. A refused move prevents the next node, not side effects already performed by the current handler.[](source:handlers)[](source:native)

The retained port is a function signature, not a runtime engine registry. Lab 13's Vitest resolver substitutes the module; explicit tests prove the substituted runner actually executes.[](source:swap)[](source:port-test)

## How does a TaskSpec become executable policy? {#policy}

`WorkflowGraph` contains node names, edges, start, terminals, and guard names. Strict parsing rejects extra fields such as `claims` or `events`. It is neither the repository's Graphify index nor a knowledge graph.[](source:shape)[](source:lesson17)

Admission checks four cross-field rules: the start exists, edge endpoints exist, cited guards are declared, and no edge leaves a terminal. Engine wiring separately checks guard implementations and nonterminal handlers. These are not a proof of reachability or termination.[](source:shape)[](source:native)

| Admitted TaskSpec condition | Graph derivation before dispatch |
| --- | --- |
| Empty `approvalRequired` | Remove `awaiting_approval` and incident edges. |
| Empty `evidenceQueries` | Remove `grounded` and incident edges. |
| Nonempty `evidenceQueries` | Remove the direct `started` to `calling` bypass. |
| Empty `allowedTools` | Keep the gate: an untrusted reply can still request a forbidden tool. |

These are implemented rules, not a framework optimizer. Derivation drops unused guard names and re-admits the result. `dispatch` passes the same spec to graph derivation and `startJob`.[](source:derive)[](source:dispatch)

| Lesson | Contribution and present status |
| --- | --- |
| 0017 | [WorkflowGraph and post-run walker](source:lesson17): implemented in lab 12. |
| 0018 | [Interpreter and checkpoint resume](source:lesson18): implemented in lab 12. |
| 0019 | [Parking and cross-process approval](source:lesson19): implemented in lab 12. |
| 0020 | [LangGraph traversal and thread resume](source:lesson20): implemented for evaluation only. |
| 0021 | [Spec-derived graphs and Skip decision](source:lesson21): implemented; native engine retained. |

Earlier lessons label later work as planned. Those labels describe the lesson's point in time, not missing code today.

## How does the retained engine interrupt and resume? {#file-protocol}

This sequence shows an approved held tool with `park: true` and no in-process approver. It starts at the gate after the first model reply. Different CLI invocations may run in separate processes.[](source:handlers)[](source:file-resume)

@sequence id=file-execution title="Retained protocol: checkpoint file survives the process"
| role frontend | CLI invocations |
| role backend | Application execution |
| role database | Separate files |
| actor cli-file | CLI processes | frontend | source:file-resume |
| actor native-run | Native runGraph | backend | source:native |
| actor job-handler | Job handlers | backend | source:handlers |
| actor job-files | Checkpoint and trace | database | source:files |
| phase | Execute to a held approval |
| cli-file | native-run | startJob with park enabled |
| native-run | job-handler | run gating after model reply |
| job-handler | job-files | append gate event: hold |
| job-handler | native-run | propose awaiting_approval | return |
| native-run | job-files | edge accepted; save step 4, verdict null |
| native-run | job-handler | enter awaiting_approval |
| job-handler | native-run | return park: no event | return |
| native-run | cli-file | parked: no new save or step | return |
| phase | Process may exit; later CLI writes a verdict |
| cli-file | job-files | parse checkpoint; answerParked; write approved |
| phase | A fresh process resumes the saved position |
| cli-file | job-files | parse checkpoint; reopen trace for append |
| cli-file | native-run | resumeJob at awaiting_approval |
| native-run | job-handler | run handler with saved verdict |
| job-handler | job-files | append approval event now |
| job-handler | native-run | propose tool_ran | return |
| native-run | job-files | after edge check, save next position |
| native-run | cli-file | tool, call 2, then landed | return |

`park` is not a transition: it checks no edge, advances no step, and writes no checkpoint. The accepted move into `awaiting_approval` already saved the waiting state.[](source:native)

The queue is a read-only filter over latest checkpoints at `awaiting_approval` with a null verdict. `answerParked` returns updated state; the CLI writes it. Only the resumed handler appends the approval event.[](source:queue)[](source:file-resume)[](source:trace)

With the evaluation runner behind this same port, Hermes still reads its file. Each `runGraph` call creates a new MemorySaver and random thread; it does not resume the old framework thread.[](source:port)

## How is LangGraph thread resume different? {#thread-protocol}

This is a separate evaluation protocol, not the continuation of the previous sequence. `startOnThread` and `answerOnThread` share a saver and thread ID. Only in-process MemorySaver resume was tested.[](source:thread)[](source:limits)

@sequence id=thread-execution title="Evaluation only: interrupt and Command on the same thread"
| role frontend | Thread API caller |
| role external | Evaluated LangGraph engine |
| role backend | Application node wrapper |
| role database | Framework thread state |
| actor caller-thread | Thread caller | frontend | source:thread |
| actor framework-run | LangGraph engine | external | source:command |
| actor wrapped-node | Paused node | backend | source:runner |
| actor thread-store | MemorySaver | database | source:limits |
| phase | Start and interrupt |
| caller-thread | framework-run | startOnThread on thread T |
| framework-run | wrapped-node | enter awaiting_approval; arrival save 4 |
| wrapped-node | framework-run | handler parks; interrupt(position) |
| framework-run | thread-store | keep interrupted thread T |
| framework-run | caller-thread | parked at awaiting_approval | return |
| phase | Resume with the same saver and thread ID |
| caller-thread | framework-run | answerOnThread: Command resume approved |
| framework-run | thread-store | read paused state for T |
| framework-run | wrapped-node | restart node; save Hermes step 4 again |
| wrapped-node | framework-run | handler parks again; interrupt() |
| framework-run | wrapped-node | interrupt returns validated approved | return |
| wrapped-node | framework-run | handler records approval; propose tool_ran | return |
| framework-run | caller-thread | guarded execution continues to landed | return |

The paused handler runs three times across the protocol: initial park, restarted park, then execution with the answer applied. Pre-interrupt side effects can repeat. The tests observe duplicate Hermes checkpoint step 4.[](source:runner)[](source:resume-test)

The verdict schema admits only `approved` or `denied`. Tests reject an invalid answer and a thread with no paused run. Neither case adds a trace event.[](source:thread)[](source:command)[](source:resume-test)

## Which record answers which question? {#records}

| Record | Purpose, contents, and lifetime |
| --- | --- |
| Workflow policy | What may happen: names, edges, and guard names. Full or TaskSpec-derived; not mutated by execution. No events or evidence claims. |
| Execution trace | What happened: ordered events appended by handlers and final reporting. The approval event appears on resume, not when a verdict is written into state. |
| Hermes checkpoint | Where to continue: latest `job`, `step`, `node`, and `JobState`, including pending calls and verdict. Replaced after accepted moves; strict parse rejects event-history fields. |
| Framework checkpoint, evaluation only | LangGraph channels `at` and `wanted`, plus framework-managed thread state. Additional to the Hermes checkpoint, not its replacement in the port experiment. |

The separation is enforced by [workflow admission](source:shape), [checkpoint admission](source:checkpoint), [trace appends](source:trace), and [framework channel definitions](source:runner).

The walker checks a recorded path after execution; the interpreter checks a proposed move before execution reaches the next node. Both use `findOpenEdge`. A legal incomplete trace is not proof of completion or safe replay.[](source:walker)[](source:lesson18)

A checkpoint cannot preserve an in-flight call, timer, or abort controller. A resumed run arms fresh bounds. A crash can leave `call_started` in the trace but no corresponding checkpoint advance. Neither record knows unknown dead-call spend; tools may run again.[](source:lesson18)[](source:drive)

## What was retained, rejected, and left open? {#decision-and-evidence}

| Option or capability | Evaluation outcome |
| --- | --- |
| Native interpreter, graph, guards, file resume, queue | Retained for this course loop. This is not a production-readiness claim. |
| Wrap LangGraph behind `runGraph` | Implemented and measured, but not selected: moved traversal only. Historical counts were 66 interpreter lines versus 157 runner lines. |
| Adopt framework-owned state and resume | Not selected: competing waiting records and node re-execution conflict with keeping job truth application-owned. The thread experiment is not a completed migration. |
| Engine substitution port and lab 13 harness | Retained. Tests check module identity and count actual framework runs, rather than assuming a green suite proves substitution. |
| Durable saver, shared workers, streamed node progress, multiple agents | Extension points or revisit triggers, not implemented guarantees of this evaluation. |

ADR 0001 records these choices and counts, excluding comments and blank lines. Its dependency count is two pinned packages plus 19 transitive additions: 2 + 19 = 21 packages, excluding pre-existing Zod. These are historical code/dependency measurements, not speed or quality benchmarks.[](source:adr)[](source:adr-future)

@callout level=warning title="Evidence gaps and fresh test results"
| The historical lab report says 107 tests passed on 2026-10-30. That result was not reproduced in full today. |
| The fresh lab 12 run passed 66 of 74 tests; eight failed because recorded JSONL fixtures were absent. The combined run then terminated lab 13. |
| A separate focused lab 13 run passed all 14 tests across port substitution, step bounds, spec-graph execution, and native thread resume. |
| Recorded-trace checks in lab 13 also encountered missing fixtures. No traces were regenerated, and no durable saver or cross-process LangGraph resume was tested. |

The historical result is recorded in [lab 13's measurements](source:historical); the focused behavior assertions are visible in [port tests](source:port-test) and [resume tests](source:resume-test).

File checkpoint wiring uses synchronous direct replacement, not a demonstrated atomic commit with trace appends. Approval identity, concurrency control, and exactly-once side effects are not established by this slice. Rule derivation is hand-maintained against handler behavior, not mechanically proven.[](source:files)[](source:file-resume)[](source:rule-limits)[](source:lesson19)

@callout level=note title="Graphify was the map; source was the authority"
| Started from the existing 1,678-node graph at HEAD 47a044493becde71515dc0c3546c085a0bdedd80. No rebuild or update was run. |
| Graph vocabulary selected: workflow, graph, spec, admission, interpreter, walker, handler, engine, checkpoint, interrupt, resume, skip. |
| Broad BFS queries were narrowed to admitWorkflowGraph, native runGraph, graphForSpec, Native interrupt and Command resume, and the lesson 0021 ADR node. |
| Explicit extracted call edges led from graphForSpec to admitWorkflowGraph and from runGraph to findOpenEdge. The ADR node's references led to the decision and engine-port evidence. |
| One graph edge, main to partD, is INFERRED as an indirect collection call. It was not used as proof of engine behavior. Shared policy ownership is a source-backed synthesis, not a conclusion from graph proximity. |
| Semantic graph nodes for lessons 0020–0021 lack node-level line locations; their lesson and code ranges were inspected directly before citation. Graph connectivity alone proves no runtime semantics. |

All page citations pin committed source at HEAD. The working tree includes a changed `walker.ts` that ignores model metadata while retaining trace line numbers; it was inspected but is not presented as committed evidence. Other pre-existing changes were left untouched.

Graph extraction token cost for this investigation: zero; the graph was queried, not rebuilt. This does not claim the assistant's total token usage was zero.

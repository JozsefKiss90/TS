# Phase 3: LangGraph and graph orchestration (part 2) {#langgraph-orchestration-phase-3-2}

The workflow graph is a file of names that a strict parse admits. A TaskSpec can cut it down to one job's graph before the job starts. Lab 13 runs the same graph on LangGraph.js behind the `runGraph` signature. Only the choice of which node runs next moves to the framework.[](source:wg-shape)[](source:gfs-rules)[](source:l20-layers)

@answer scope="Lessons 0017 to 0021 · labs 12 and 13 · ADR 0001"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source wg-shape title="workflow-graph.ts: the strict shape" path=hermes-sdk-lab/12-workflow-graph/src/workflow-graph.ts lines=35:63
@source wg-rules title="workflow-graph.ts: the four cross-field rules and admitWorkflowGraph" path=hermes-sdk-lab/12-workflow-graph/src/workflow-graph.ts lines=86:119
@source wg-rule-tests title="workflow-graph.test.ts: each rule broken on purpose" path=hermes-sdk-lab/12-workflow-graph/tests/workflow-graph.test.ts lines=11:65
@source wg-strict-tests title="workflow-graph.test.ts: no claims, no events, six keys" path=hermes-sdk-lab/12-workflow-graph/tests/workflow-graph.test.ts lines=67:94
@source wg-disk-tests title="workflow-graph.test.ts: the job lifecycle file on disk" path=hermes-sdk-lab/12-workflow-graph/tests/workflow-graph.test.ts lines=96:129
@source interp-tests title="interpreter.test.ts: refusals before the move" path=hermes-sdk-lab/12-workflow-graph/tests/interpreter.test.ts lines=75:107
@source park-tests title="park.test.ts: a park saves nothing and resumes the step count" path=hermes-sdk-lab/12-workflow-graph/tests/park.test.ts lines=45:99
@source l17-states title="Lesson 0017: the states hiding in the code" path=lessons/0017-thinking-in-state-graphs.html lines=30:75
@source l17-strict title="Lesson 0017: the graph holds no claims or events" path=lessons/0017-thinking-in-state-graphs.html lines=200:211
@source l18-records title="Lesson 0018: the checkpoint and what it cannot hold" path=lessons/0018-the-loop-walks-the-graph.html lines=112:135
@source l19-queue title="Lesson 0019: the queue is a filter" path=lessons/0019-interruption-is-a-state.html lines=63:113
@source gfs-rules title="graph-for-spec.ts: three rules and graphForSpec" path=hermes-sdk-lab/13-graph-orchestration/src/graph-for-spec.ts lines=65:131
@source gfs-tests title="graph-for-spec.test.ts: cuts and counts for three specs" path=hermes-sdk-lab/13-graph-orchestration/tests/graph-for-spec.test.ts lines=35:106
@source gfs-walk title="graph-for-spec.test.ts: traces walked against job graphs" path=hermes-sdk-lab/13-graph-orchestration/tests/graph-for-spec.test.ts lines=133:154
@source orch-channels title="langgraph-runner.ts: two channels and the arrival" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=101:139
@source orch-nodes title="langgraph-runner.ts: nodes, router, interrupt and compile" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=141:193
@source orch-outcome title="langgraph-runner.ts: outcome, start and resume" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=195:232
@source lab13-head title="Lab 13 main.ts: the five parts" path=hermes-sdk-lab/13-graph-orchestration/src/main.ts lines=1:23
@source lab13-abc title="Lab 13 main.ts: parts a to c on a framework thread" path=hermes-sdk-lab/13-graph-orchestration/src/main.ts lines=80:148
@source lab13-de title="Lab 13 main.ts: parts d and e, job graphs" path=hermes-sdk-lab/13-graph-orchestration/src/main.ts lines=150:214
@source adr-evidence title="ADR 0001: the evidence table" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=28:41
@source adr-port title="ADR 0001: keep the port" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=43:50
@source l20-port title="Lesson 0020: the port is a signature" path=lessons/0020-langgraph-js-evaluated.html lines=28:53
@source l20-layers title="Lesson 0020: which layer moved" path=lessons/0020-langgraph-js-evaluated.html lines=127:144
@source l20-resume title="Lesson 0020: two ways to resume" path=lessons/0020-langgraph-js-evaluated.html lines=146:179
@source l21-port title="Lesson 0021: the record keeps the port" path=lessons/0021-the-spec-decides-the-graph.html lines=194:197

## How is a workflow graph admitted? {#langgraph-orchestration-phase-3-b5b0a61f}

A **workflow graph** is the states a job may be in and the moves it may make between them, held as data. Lab 12 keeps it as a JSON file with six fields, and each field is a name or a list of names.[](source:wg-shape)

@workflow id=graph-admission title="How admitWorkflowGraph answers"
| raw | Bytes parsed as JSON | external |
| shape | Strict shape holds? | backend |
| rules | Four rules hold? | backend |
| graph | Admitted graph | database |
| reasons | Rejections listed | external |
| raw > shape | |
| shape > rules | yes |
| shape > reasons | no |
| rules > graph | yes |
| rules > reasons | no |

The shape is strict, so any unknown key fails at the root. A `claims` key or an `events` key is refused, and a test reads the six keys of the shape.[](source:wg-strict-tests)

| Rule | Rejection message when it breaks |
| --- | --- |
| The start node is declared | The start node must be one of the declared nodes. |
| Every edge joins declared nodes | The edge names a node the graph does not declare. |
| Every guard an edge cites is declared | The edge cites a guard the graph does not declare. |
| No edge leaves a terminal node | The edge leaves a terminal node. |

The function `admitWorkflowGraph` returns the graph or a list of reasons, and it throws nothing.[](source:wg-rules) The tests break each rule once and find the rule's words in the rejection.[](source:wg-rule-tests) The job lifecycle file passes, and its six terminal nodes are the six outcomes the supervisor reports.[](source:wg-disk-tests)

The engine tests use small toy graphs. A move with no edge is refused before it happens, and no checkpoint is saved for it.[](source:interp-tests) A park saves nothing, and a resume from the parked position continues the step count.[](source:park-tests)

## Which record holds what across lessons 0017 to 0019? {#langgraph-orchestration-phase-3-7f988ff6}

Lesson 0017 read the supervisor's trace events as states. That reading gives 13 states, 26 edges and 6 guards.[](source:l17-states)

@workflow id=job-lifecycle title="The job lifecycle graph of lesson 0017, failure exits drawn once"
| role backend | State a run passes through |
| role database | Terminal node |
| started | started | backend |
| noevidence | no_evidence | database |
| grounded | grounded | backend |
| calling | calling | backend |
| exits | Four failure outcomes | database |
| replied | replied | backend |
| landed | landed | database |
| gating | gating | backend |
| toolran | tool_ran | backend |
| waiting | awaiting_approval | backend |
| started > grounded | |
| started > calling | |
| started > noevidence | |
| grounded > calling | |
| calling > replied | |
| calling > exits | |
| replied > landed | reply_finished |
| replied > gating | reply_wants_tool |
| gating > toolran | gate_decided |
| gating > waiting | gate_held |
| waiting > toolran | verdict_answered |
| toolran > gating | |
| toolran > calling | |

| Record | What it answers, and how it changes |
| --- | --- |
| Workflow graph | What a job may do. It holds names only and refuses claims and events. |
| Trace | What the run did. One line is appended per event, and no line is rewritten. |
| Checkpoint | Where the run is. The file is replaced on every step. |
| Approval queue | Which jobs wait. It is a filter over checkpoints, not a record of its own. |

The graph refuses claims and events because its shape is strict.[](source:l17-strict) A **checkpoint** is the job state plus the node the run enters next, written after every step. It cannot hold the deadline timer, the abort controller, or a model call in flight.[](source:l18-records)

A verdict is state first. The resumed handler turns it into an approval event later.[](source:l19-queue)

## Which nodes and edges does a TaskSpec remove? {#langgraph-orchestration-phase-3-ca69bcc4}

A **job graph** is the workflow graph one job runs under: the full graph without the nodes and edges its TaskSpec makes unreachable. The function `graphForSpec` builds it from three rules.[](source:gfs-rules)

| Spec field and value | What the rule removes, and why |
| --- | --- |
| `approvalRequired` empty | It removes `awaiting_approval` and its edges, because the gate never answers hold. |
| `evidenceQueries` empty | It removes `grounded` and its edges, because no pack can ground the job. |
| `evidenceQueries` listed | It removes the edge from `started` to `calling`, so no model call starts before the evidence. |
| `allowedTools` empty | It removes nothing, because the model may still name a tool, and the gate must refuse it. |

The function drops guards that no remaining edge cites. It then passes the result through `admitWorkflowGraph`, so a job graph holds names only.[](source:gfs-rules)

| Graph | Nodes, edges and guards |
| --- | --- |
| Lab 12's full file | 13 nodes, 26 edges, 6 guards |
| The audit | 11 nodes, 17 edges, 3 guards |
| The audit with one tool held | 12 nodes, 22 edges, 6 guards |
| The audit with evidence queries | 12 nodes, 20 edges |

The full graph stays the same after each call, and the same spec gives the same graph.[](source:gfs-tests) All seven recorded traces walk legal and complete on their own spec's job graph. The parked audit's trace fails on the plain audit's graph at line 5, with no edge from `gating` to `awaiting_approval`.[](source:gfs-walk)

## How does lab 13 build a LangGraph.js graph from the same file? {#langgraph-orchestration-phase-3-5dd5d3ce}

The function `orchestrate` builds one LangGraph.js graph for one lab 12 graph. The framework state has two channels: `at` holds where the run stands, and `wanted` holds the move the last handler asked for.[](source:orch-channels)

Each lab 12 node becomes a framework node with the same name. A terminal node goes to `END`. Each other node gets one **conditional edge**, an edge whose target a router function picks at run time from a list of allowed targets.[](source:orch-nodes)

The router calls lab 12's `findOpenEdge` and goes to `END` when the edge is closed. The node it picks makes the move on arrival: it adds one to the step and saves through lab 12's checkpoint port.[](source:orch-channels)[](source:orch-nodes)

A **checkpointer** is the LangGraph.js object that saves the framework's state after each step, grouped by thread. The runner compiles with a fresh `MemorySaver` unless the caller passes a saver.[](source:orch-nodes)

When a handler parks, the node calls `interrupt()`. Under `Command({ resume })`, the framework restarts that node. The handler parks again, `interrupt()` returns the answer, and the handler runs a third time with the answer in its state.[](source:orch-nodes)

The router cannot write state. So after a run that ended at `END`, the runner asks `findOpenEdge` again to name the refusal. A resume sent to a thread with nothing paused is refused before the framework runs.[](source:orch-outcome)

## What do the lab 13 parts run? {#langgraph-orchestration-phase-3-abac8198}

Lab 13 has five parts, each started with `pnpm job` and a letter. Parts d and e run on lab 12's own interpreter. The engine swap lives only in the Vitest config.[](source:lab13-head)

| Part | What it runs |
| --- | --- |
| a | The audit on a framework thread. It prints the lab 12 checkpoints and the framework checkpoints side by side. |
| b | A held call paused by `interrupt()` and resumed by `Command` on the same thread. It prints both records that say the job waits. |
| c | A resume value of `maybe`, which the verdict schema refuses. The trace keeps its length. |
| d | Three specs and their three job graphs, with each cut and the field that caused it. |
| e | The audit through `dispatch`, then two moves that a job graph refuses. |

Parts a to c each make a new `MemorySaver` in memory. No part writes a framework checkpoint to disk.[](source:lab13-abc)

Part e hands the audit's job graph a spec that holds a tool. It also walks the parked audit's trace against both the held graph and the audit's graph.[](source:lab13-de)

## What does the runGraph port keep stable? {#langgraph-orchestration-phase-3-9169d994}

A **port** is an interface the caller owns, written in the caller's own words. Here the port is the signature of lab 12's `runGraph`.[](source:l20-port)

@architecture id=engine-port title="Two engines behind one runGraph signature"
| role frontend | Signature lab 12 owns |
| role backend | Lab 12 code |
| role external | Lab 13 only |
| role database | Stored record |
| port | runGraph signature | frontend |
| native | Lab 12 interpreter | backend |
| runner | LangGraph.js runner | external |
| shared | Guards and handlers | backend |
| ckpt | Lab 12 checkpoint port | database |
| saver | MemorySaver per call | external |
| port > native | normal runs |
| port > runner | test swap | dashed |
| native > shared | |
| runner > shared | |
| native > ckpt | after each move |
| runner > ckpt | on arrival |
| runner > saver | | dashed |

A Vitest plugin replaces lab 12's interpreter with the runner wherever a file imports it. Lab 12's 74 tests then pass unchanged, and a port test checks that the swap happened.[](source:l20-port)

| Layer | What changed under the port |
| --- | --- |
| Which node runs next | The framework's loop replaces the `for` loop in `runGraph`. |
| Whether a move is allowed | Nothing. The router calls the same `findOpenEdge`. |
| The move and its save | The arriving node saves through lab 12's port. |
| A pause | The handler still parks, and the node calls `interrupt()`. |
| A step limit | The framework adds one, and the runner raises it to 10,000. |

The evidence in ADR 0001 says the guards, the checkpoint save and the pause all stayed with Hermes. Removing each one fails 2, 14 and 13 tests.[](source:adr-evidence)[](source:l20-layers) A **thread** is the id under which a checkpointer groups the records of one run. Under the port each call gets a new thread, and nobody continues it.[](source:l20-resume)

ADR 0001 keeps the signature as the one place an engine plugs in. Lab 13's test swap can measure a later candidate with one new file.[](source:adr-port)[](source:l21-port)

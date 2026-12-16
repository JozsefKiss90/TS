# Phase 3: LangGraph and graph orchestration (part 3) {#langgraph-orchestration-phase-3-3}

A TaskSpec cuts the full graph down to one job's graph before the job starts. Lab 13 runs that graph on LangGraph.js behind the `runGraph` signature, and only the choice of the next node moves to the framework. ADR 0001 skips the framework for the loop and keeps the signature as the place an engine plugs in.[](source:gfs-rules)[](source:l20-layers)[](source:adr-decision)

@answer scope="Lessons 0020 and 0021 · lab 13 · ADR 0001 · course decision, not a Hermes OS record"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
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
@source adr-head title="ADR 0001: status, scope and question" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=1:7
@source adr-options title="ADR 0001: the three options" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=20:26
@source adr-decision title="ADR 0001: decision and consequences" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=43:58
@source adr-revisit title="ADR 0001: when to revisit" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=60:66
@source l21-dispatch title="Lesson 0021: the graph refuses what the spec ruled out" path=lessons/0021-the-spec-decides-the-graph.html lines=138:178
@source l21-adr title="Lesson 0021: the decision on LangGraph.js" path=lessons/0021-the-spec-decides-the-graph.html lines=181:204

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

## What did ADR 0001 decide about the engine and the job graph? {#langgraph-orchestration-phase-3-f1662c93}

An **architecture decision record** is a short file that records one design decision: the options, the evidence, the choice, and when to revisit it.[](source:l21-adr) ADR 0001 is a course decision for labs 12 and 13, not a Hermes OS record.[](source:adr-head)

@workflow id=spec-to-run title="One TaskSpec feeds the job graph and the run"
| spec | Admitted TaskSpec | external |
| full | Full graph | database |
| derive | graphForSpec | backend |
| admit | admitWorkflowGraph | backend |
| jobgraph | Job graph | database |
| run | startJob, either engine | backend |
| trace | Trace | database |
| walk | Walk the trace | backend |
| spec > derive | |
| full > derive | |
| derive > admit | |
| admit > jobgraph | |
| spec > run | |
| jobgraph > run | |
| run > trace | |
| trace > walk | |
| jobgraph > walk | |

The function `dispatch` builds the **job graph** from the spec and passes the same spec to `startJob`. The audit, dispatched this way, lands at 2 calls and 80 tokens.[](source:l21-dispatch)

| Run with a mismatched spec | Result and cost before the refusal |
| --- | --- |
| A held spec on the audit's job graph | The run stops with `no_edge` at step 4, before `awaiting_approval`. It made one model call. |
| No pack on the evidence job's graph | The run stops with `no_edge` at step 1, before `calling`. It made no model call. |

Lab 12's interpreter and the LangGraph.js runner both refuse both moves. The job graph holds the rule, so the engine does not change the result.[](source:l21-dispatch)[](source:adr-evidence)

| Option | What it means, and what the lessons measured |
| --- | --- |
| Adopt | The framework keeps the record and the resume. Two records then say a job waits, and the paused node reruns. |
| Wrap | The framework runs behind `runGraph`. It took over traversal only, with 157 code lines in place of 66. |
| Skip | Lab 12's interpreter runs the graph. Checkpoint resume, a verdict from another process, and job graphs all work without the framework. |

The two pinned framework packages bring 19 more packages into the lockfile.[](source:adr-evidence)[](source:adr-options) ADR 0001 chose Skip and kept the port. Lab 13 stays in the workspace as the place to measure a later candidate.[](source:adr-decision)

@callout level=warning title="What ADR 0001 did not evaluate"
| The evidence names only `MemorySaver`, which keeps records in memory. No durable LangGraph.js checkpointer was evaluated. |
| A durable store shared by several workers is a reason to revisit. ADR 0001 reports no test of it. |
| Under the framework's own resume, the paused handler runs three times. A side effect before a pause would repeat. |
| Node progress streamed to a client, and several agents in one graph, are also reasons to revisit. |

ADR 0001 records these limits in its consequences and its revisit list.[](source:adr-decision)[](source:adr-revisit)[](source:adr-evidence)

| Claim | Label, and the record that governs it |
| --- | --- |
| Graph admission with named guards, and the trace walk | Implemented in lab 12, per lesson 0017. |
| The interpreter, node handlers and the file checkpoint | Implemented in lab 12, per lesson 0018. |
| A parked run, the approval queue and verdict resume | Implemented in lab 12, per lesson 0019. |
| LangGraph.js behind `runGraph`, with in-memory saves only | Implemented in lab 13, per lesson 0020. |
| A job graph built from the spec, and `dispatch` | Implemented in lab 13, per lesson 0021. |
| Skip LangGraph.js and keep the port | Implemented in labs 12 and 13; ADR 0001 records the decision. |
| Hermes OS keeps job truth in its own files | Accepted as Hermes OS ADR-0018, as cited by ADR 0001. |
| A Hermes `--no-writeback` job skips `awaiting_approval` | Proposed clarification in the Hermes OS job control plane note, per lesson 0021. |

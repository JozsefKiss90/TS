# Phase 3: LangGraph and graph orchestration (part 3) {#langgraph-orchestration-phase-3-3}

ADR 0001 chose to skip LangGraph.js for the loop and to keep the `runGraph` signature as the place an engine plugs in. The job graph, built from the TaskSpec, holds each job's rules, so both engines refuse the same moves.[](source:adr-decision)[](source:l21-dispatch)

@answer scope="Lesson 0021 and ADR 0001 · course decision, not a Hermes OS record"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source adr-head title="ADR 0001: status, scope and question" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=1:7
@source adr-options title="ADR 0001: the three options" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=20:26
@source adr-evidence title="ADR 0001: the evidence table" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=28:41
@source adr-decision title="ADR 0001: decision and consequences" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=43:58
@source adr-revisit title="ADR 0001: when to revisit" path=docs/adr/0001-skip-langgraph-js-keep-the-port.md lines=60:66
@source l21-dispatch title="Lesson 0021: the graph refuses what the spec ruled out" path=lessons/0021-the-spec-decides-the-graph.html lines=138:178
@source l21-adr title="Lesson 0021: the decision on LangGraph.js" path=lessons/0021-the-spec-decides-the-graph.html lines=181:204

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

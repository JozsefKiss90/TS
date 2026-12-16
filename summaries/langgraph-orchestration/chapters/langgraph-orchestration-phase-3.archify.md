# Phase 3: LangGraph and graph orchestration {#langgraph-orchestration-phase-3}

Lab 12 runs a job as a walk over a graph file. Each handler names the next node, and `runGraph` checks the edge before it saves a checkpoint and moves. A held tool call can stop the run with no process behind it, and a second process answers it through the checkpoint file.[](source:interp-loop)[](source:main-parts)

@answer scope="Lessons 0018 and 0019 · lab 12 code and tests · lab 13 runner where it reuses lab 12"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source interp-types title="interpreter.ts: Move, Park, Position and the refusal types" path=hermes-sdk-lab/12-workflow-graph/src/interpreter.ts lines=34:83
@source interp-loop title="interpreter.ts: the runGraph loop" path=hermes-sdk-lab/12-workflow-graph/src/interpreter.ts lines=85:131
@source edge-check title="walker.ts: findOpenEdge, shared by the walker and the interpreter" path=hermes-sdk-lab/12-workflow-graph/src/walker.ts lines=62:81
@source gate-handlers title="handlers.ts: the gating and awaiting_approval handlers" path=hermes-sdk-lab/12-workflow-graph/src/handlers.ts lines=331:396
@source drive title="handlers.ts: startJob, resumeJob, finishJob and drive" path=hermes-sdk-lab/12-workflow-graph/src/handlers.ts lines=479:570
@source runner-limit title="langgraph-runner.ts: the step limit the runner raises" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=70:75
@source runner-port title="langgraph-runner.ts: lab 12's signature on the framework" path=hermes-sdk-lab/13-graph-orchestration/src/langgraph-runner.ts lines=234:244
@source bound title="bound.test.ts: a 40-step loop through the runner and at the default limit" path=hermes-sdk-lab/13-graph-orchestration/tests/bound.test.ts lines=43:53
@source load title="load-graph.ts: read a graph file and admit it" path=hermes-sdk-lab/12-workflow-graph/src/load-graph.ts lines=10:17
@source same-job title="graph-run.test.ts: nine scenarios, supervisor and graph side by side" path=hermes-sdk-lab/12-workflow-graph/tests/graph-run.test.ts lines=80:119
@source refusals title="graph-run.test.ts: a removed edge and a guard that says no" path=hermes-sdk-lab/12-workflow-graph/tests/graph-run.test.ts lines=121:160
@source killed title="graph-run.test.ts: a job killed inside call 2, resumed two ways" path=hermes-sdk-lab/12-workflow-graph/tests/graph-run.test.ts lines=162:214
@source parked-tests title="parked-run.test.ts: park, answer out of process, resume" path=hermes-sdk-lab/12-workflow-graph/tests/parked-run.test.ts lines=40:151
@source main-files title="main.ts: the checkpoint file and the checkpoint read" path=hermes-sdk-lab/12-workflow-graph/src/main.ts lines=169:189
@source main-trace title="main.ts: the appending trace file" path=hermes-sdk-lab/12-workflow-graph/src/main.ts lines=325:340
@source main-parts title="main.ts: parts G to J, one process each" path=hermes-sdk-lab/12-workflow-graph/src/main.ts lines=369:481
@source queue title="queue.ts: parkedJobs and answerParked" path=hermes-sdk-lab/12-workflow-graph/src/queue.ts lines=21:49
@source queue-tests title="queue.test.ts: the filter and the three refusals" path=hermes-sdk-lab/12-workflow-graph/tests/queue.test.ts lines=29:82

## What does one step of the graph interpreter do? {#langgraph-orchestration-phase-3-58816adf}

A **graph interpreter** is the loop that runs one node's handler, checks the move against the graph, saves a checkpoint, and moves. In lab 12 this loop is `runGraph`. Before any handler runs, it throws if a guard has no function or a non-terminal node has no handler.[](source:interp-loop)

@workflow id=interpreter-step title="One pass of the runGraph loop in lab 12"
| from | Position | backend |
| terminal | Terminal node? | backend |
| handler | Run the handler | backend |
| parked | Handler parked? | backend |
| edge | Open edge? | backend |
| refuse | Typed refusal | external |
| save | Save checkpoint | database |
| park-out | Parked result | external |
| done | Run ends | external |
| from > terminal | |
| terminal > done | yes |
| terminal > handler | no |
| handler > parked | |
| parked > park-out | yes |
| parked > edge | no |
| edge > refuse | no |
| edge > save | yes |
| save > terminal | |

@steps id=interpreter-step-notes
| s-terminal | Terminal node? | A **terminal node** is a state a run may end in, and no edge leaves it. The loop returns `ok: true` there. | interpreter-step | terminal |
| s-handler | Run the handler | A **node handler** does one node's work, records its trace event, and names the node it wants next. | interpreter-step | handler |
| s-parked | Handler parked? | A **parked run** is a run its handler stopped at a node, with no process holding it. Nothing is saved or recorded. | interpreter-step | parked |
| s-edge | Open edge? | The function `findOpenEdge` looks for an edge from here to there. A guarded edge asks its **guard** about the event just recorded. | interpreter-step | edge |
| s-refuse | Typed refusal | A missing edge gives `no_edge`. A guard that says no gives `guard_refused` with the guard names. No checkpoint follows. | interpreter-step | refuse |
| s-save | Save checkpoint | The step count rises by one. The checkpoint port receives the job, the step, the node entered next, and the state. | interpreter-step | save |

The handler never decides whether its move is allowed. The gating handler records the gate event and asks for `awaiting_approval` only when the gate says hold.[](source:gate-handlers)[](source:interp-types) The walker uses the same `findOpenEdge` after a run, so both read the graph the same way.[](source:edge-check)

The functions `startJob` and `resumeJob` both call one wiring function. It builds a fresh context, calls `runGraph`, and writes `job_ended` when the run reaches a terminal node.[](source:drive)

Lab 13 gives LangGraph.js the same signature. Its `runGraph` is typed `typeof Lab12.runGraph` and starts each call on a fresh thread with a random id.[](source:runner-port)

LangGraph.js stops a run after 25 steps by default, so the runner raises the limit to 10,000. A 40-step toy loop lands through the runner and fails at the default.[](source:runner-limit)[](source:bound)

## How do the tests show that the graph decides each move? {#langgraph-orchestration-phase-3-5ab2a6c0}

Every test reads the graph through `loadGraph`. That function parses the file with `admitWorkflowGraph` and throws with every rejection when the parse refuses it.[](source:load)

Nine scenarios run through lab 07's supervisor and through the graph. Each pair returns the same report and the same events, and each trace walks legal and complete.[](source:same-job)

| Test | Measured result |
| --- | --- |
| The edge from `tool_ran` to `calling` is removed | The run stops with `no_edge` at step 5. The fake saw one call, and the last checkpoint stands at step 4. |
| The guard `reply_finished` always says no | The run stops with `guard_refused` at step 3, from `replied` to `landed`. |
| The process dies inside call 2 | The checkpoint resume lands at 2 calls and 80 tokens. The trace resume lands at 3 calls. |
| A held call, nobody wired, `park` set | The run parks at step 4 after one model call. The trace ends at the gate event. |
| The parked job is approved and resumed | The run lands at 2 calls and 80 tokens. The trace of nine events walks legal and complete. |
| The parked job resumes before any answer | The run parks again at step 4. It records no event and saves no checkpoint. |

The killed run leaves two `call_started` events in a row in one trace. The walker refuses that trace at line 7, because a call went out and never came back.[](source:killed)[](source:refusals)[](source:parked-tests)

## Which files carry a parked job between processes? {#langgraph-orchestration-phase-3-0a3dd1c4}

The lab 12 wiring keeps two files for a parked job. The checkpoint file is replaced on every save. The trace file gets one appended line per event, and a resume does not truncate it.[](source:main-files)[](source:main-trace)

@sequence id=parked-processes title="Parts G to J of lab 12, each in its own process"
| role frontend | Shell process |
| role database | File on disk |
| actor part-g | Part G | frontend |
| actor part-h | Part H | frontend |
| actor part-i | Part I | frontend |
| actor part-j | Part J | frontend |
| actor files | Checkpoint and trace | database | source:main-files |
| phase | The run parks |
| part-g | files | append trace lines 1 to 4 |
| part-g | files | save checkpoint, step 4, verdict null |
| phase | Another process lists and answers |
| part-h | files | read every checkpoint file |
| files | part-h | one job waits | return |
| part-i | files | write approved into the checkpoint |
| phase | A fresh process resumes |
| files | part-j | parsed checkpoint at step 4 | return |
| part-j | files | append approval, tool result, call 2, end |

Every part reads the graph through the same `loadGraph` call.[](source:load) Each checkpoint read goes through `admitCheckpoint`, so bytes on disk are parsed and never cast.[](source:main-files)

Part I writes the verdict and records no event. Part J reads the verdict back, and its handler records the approval event. The trace cannot show that three processes wrote it.[](source:main-parts)

## What is the approval queue? {#langgraph-orchestration-phase-3-09a0fd16}

The **approval queue** is the set of checkpoints at `awaiting_approval` with no verdict yet. The function `parkedJobs` filters a list of checkpoints, and nothing else writes the queue.[](source:queue)

@workflow id=answer-parked title="The checks in answerParked, in order"
| cp | Parked checkpoint | database |
| at-node | At the waiting node? | backend |
| unanswered | No verdict yet? | backend |
| pending | Call pending? | backend |
| answered | Verdict in state | database |
| refused | Reason returned | external |
| cp > at-node | |
| at-node > unanswered | yes |
| at-node > refused | no |
| unanswered > pending | yes |
| unanswered > refused | no |
| pending > answered | yes |
| pending > refused | no |

The function `answerParked` writes the verdict into a copy of the checkpoint's state. It refuses a job at another node, a job already answered, and a job with nothing pending.[](source:queue)

Both functions are pure. The tests show that the answered checkpoint still passes `admitCheckpoint` after a JSON round trip. The input checkpoint keeps its null verdict.[](source:queue-tests)

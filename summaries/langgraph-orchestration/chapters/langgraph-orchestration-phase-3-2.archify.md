# Phase 3: LangGraph and graph orchestration (part 2) {#langgraph-orchestration-phase-3-2}

The workflow graph is a file of names that a strict parse admits. The approval queue is a filter over the checkpoint files, and `answerParked` writes the verdict into one job's state. The graph, the checkpoint and the trace each keep a different record.[](source:wg-rules)[](source:queue)[](source:l18-records)

@answer scope="Lessons 0017 to 0019 · lab 12 graph, queue and tests"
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
@source queue title="queue.ts: parkedJobs and answerParked" path=hermes-sdk-lab/12-workflow-graph/src/queue.ts lines=21:49
@source queue-tests title="queue.test.ts: the filter and the three refusals" path=hermes-sdk-lab/12-workflow-graph/tests/queue.test.ts lines=29:82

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

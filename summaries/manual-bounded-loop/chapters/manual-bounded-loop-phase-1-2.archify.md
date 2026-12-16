# Phase 1: The manual bounded loop (part 2) {#manual-bounded-loop-phase-1-2}

Lab 07's loop asks the model, runs the tools the spec permits, and sends the results back. Every decision it makes also lands as one line in a trace file, and a later run can rebuild its state from that file alone.[](source:l08-loop)[](source:l11-trace)[](source:rebuild)

- The API keeps no memory between requests, so Hermes resends the whole transcript on every call.[](source:l08-loop)
- The trace is read back through a parse, so one tampered line is refused and the rest still read.[](source:parse)[](source:trace-tests)
- A resumed run carries the ledger and the call count, and its deadline starts fresh.[](source:rebuild)[](source:l11-resume)

@answer scope="Lessons 0008 to 0011 · lab 07 trace code · lab 08 trace and supervisor tests"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source kinds title="trace.ts: the event kinds of lesson 0011" path=hermes-sdk-lab/07-tool-loop/src/trace.ts lines=32:100
@source ended title="trace.ts: the job_ended event" path=hermes-sdk-lab/07-tool-loop/src/trace.ts lines=121:138
@source parse title="trace.ts: TraceLine and parseTrace" path=hermes-sdk-lab/07-tool-loop/src/trace.ts lines=172:202
@source trace-tests title="trace.test.ts: parseTrace on clean and tampered text" path=hermes-sdk-lab/08-tested-adapters/tests/trace.test.ts lines=11:71
@source rebuild title="trace.ts: ResumePoint and rebuildResumePoint" path=hermes-sdk-lab/07-tool-loop/src/trace.ts lines=204:282
@source resume-test title="supervisor.test.ts: a run resumed from its own trace" path=hermes-sdk-lab/08-tested-adapters/tests/supervisor.test.ts lines=178:201
@source trace-head title="trace.ts: what the trace answers" path=hermes-sdk-lab/07-tool-loop/src/trace.ts lines=1:27
@source port title="trace.ts: TracePort" path=hermes-sdk-lab/07-tool-loop/src/trace.ts lines=158:170
@source l08-wire title="Lesson 0008: three blocks on the wire" path=lessons/0008-tool-use-the-loops-heartbeat.html lines=63:135
@source l08-loop title="Lesson 0008: the loop, and what it costs" path=lessons/0008-tool-use-the-loops-heartbeat.html lines=137:206
@source l09-spec title="Lesson 0009: the bounds move into the spec" path=lessons/0009-bounds-and-termination.html lines=30:60
@source l09-moments title="Lesson 0009: enforcement has three moments" path=lessons/0009-bounds-and-termination.html lines=84:137
@source l09-partial title="Lesson 0009: one controller, every bound" path=lessons/0009-bounds-and-termination.html lines=140:172
@source l10-levels title="Lesson 0010: permission gets a third level" path=lessons/0010-approval-gates-and-permissions.html lines=30:71
@source l10-port title="Lesson 0010: the operator is a port" path=lessons/0010-approval-gates-and-permissions.html lines=87:125
@source l10-race title="Lesson 0010: the wait races the bounds" path=lessons/0010-approval-gates-and-permissions.html lines=154:176
@source l11-trace title="Lesson 0011: a report is a summary, a trace is the record" path=lessons/0011-the-trace-is-what-happened.html lines=29:78
@source l11-boundary title="Lesson 0011: reading your own past is a boundary" path=lessons/0011-the-trace-is-what-happened.html lines=92:112
@source l11-resume title="Lesson 0011: resume from the file" path=lessons/0011-the-trace-is-what-happened.html lines=142:170

## What does a trace line hold, and how is it read back? {#manual-bounded-loop-phase-1-ad107530}

A **trace** is the durable, append-only record of one job's events, written as each event happens. Lab 07 declares the events as one Zod schema, discriminated on `kind`.[](source:kinds)

| Event kind | What it records |
| --- | --- |
| `job_started` | The title, owner, instruction and ceiling, plus carried counts on a resumed run. |
| `call_started` | The number of the model call that began. |
| `reply` | The stop cause, text, tool calls, token counts and the provider's request id. |
| `gate` and `approval` | The gate's decision for one tool, and the operator's verdict on a held call. |
| `tool_result` | The output of one tool call, and whether it failed. |
| `job_ended` | The outcome, call count, ledger and notes, plus any partial text.[](source:ended) |

Every event carries `at`, the time in epoch milliseconds. No event carries a sequence number, because the file is append-only and the line number serves.[](source:kinds)

`parseTrace` reads a trace file one line at a time. A line that is not JSON, or that fails the schema, comes back as a refusal with its line number.[](source:parse)

The tests build seven events in memory. When `tokensSpent` changes from 183 to the string "183", line 7 is refused and the other six lines still read.[](source:trace-tests)

## How is a run rebuilt from its trace? {#manual-bounded-loop-phase-1-ca62ca3b}

`rebuildResumePoint` folds a run's events back into the state the supervisor needs to continue. It returns `null` when the events hold no `job_started`.[](source:rebuild)

@workflow id=resume-fold title="Which events rebuild which part of the resume point"
| started | job_started | external |
| calls | call_started | external |
| replies | reply and tool_result | external |
| ended | job_ended | external |
| turns | Transcript | database |
| count | Call count | database |
| ledger | Tokens spent | database |
| started > turns | instruction |
| replies > turns | turns |
| calls > count | one each |
| ended > ledger | tokensSpent |

An aborted call still counts, because the provider still billed it. The ledger comes from `job_ended`, because only that figure includes an aborted call's estimated spend.[](source:rebuild)

`rebuildResumePoint` drops a last model turn whose tool calls got no answer. The resumed loop asks the model next, so the model gets that question again.[](source:rebuild)

The lab 08 test runs a job against the fake, rebuilds from its events, and runs again with the resume point. The second run reports three model calls, and its ledger is the first run's plus 15.[](source:resume-test)

## Why does the supervisor append through a port? {#manual-bounded-loop-phase-1-2d092bb7}

`TracePort` is the job's third port, beside the model port and the approval port. It has one method, `append`, which returns `void`.[](source:port)

The supervisor appends and never reads. The wiring decides whether events land in a file, in memory, or nowhere. A buffered sink risks losing the last events, so the wiring's file sink writes synchronously.[](source:port)

The trace records what happened and grants nothing, so deleting it changes no later decision, and editing it cannot approve a tool. The spec holds what a job may do.[](source:trace-head)

## What happens when a reply asks for a tool? {#manual-bounded-loop-phase-1-2dc1fecd}

The **tool loop** is the repeated exchange between Hermes and a model. Hermes sends the transcript, and the model asks for a tool or finishes.[](source:l08-loop)

A **tool_use** block is the model's request to run one named tool, with arguments. A **tool_result** block carries Hermes's answer and repeats the request's id in `tool_use_id`.[](source:l08-wire)

@sequence id=one-tool-call title="One tool call, answered"
| actor sup | runTask | backend |
| actor tools | tools.ts | backend |
| actor api | The API | external |
| sup | api | transcript and declared tools |
| api | sup | stop_reason tool_use, one tool_use block | return |
| sup | tools | runTool with allowedTools |
| tools | sup | ToolOutcome | return |
| sup | api | the transcript, two turns longer |
| api | sup | stop_reason end_turn and text | return |

The wire has no tool role, so a result rides inside a user message. Only `anthropic-gateway.ts` knows that spelling, and the domain calls the turn `from: "tools"`.[](source:l08-wire)

The API remembers nothing between requests, so every call resends the whole transcript. Part A's first request reports 23 input tokens and its second reports 110, for the same job.[](source:l08-loop)

`allowedTools` has two readers. It decides which tools the model hears about, and `runTool` checks the name again when a call comes back. A refused tool goes back as a failed result, and the model tries something else.[](source:l08-loop)

## What did lessons 0009 to 0011 measure? {#manual-bounded-loop-phase-1-62188b20}

**Termination** is the guarantee that a job ends after finitely many model calls, with a classified outcome. Lesson 0009 moves every bound into the spec: `maxModelCalls`, `costCeilingTokens` and `deadlineMs`.[](source:l09-spec)

The true output count arrives in the last frame of a finished reply. So the check during a call acts on an estimate, and an aborted call never learns its true cost.[](source:l09-moments)

@sequence id=budget-abort title="Part E's second call, stopped by the estimate"
| actor sup | runTask | backend |
| actor port | The gateway | backend |
| actor api | The API | external |
| sup | port | complete with onProgress |
| api | port | message_start, 110 input tokens | return |
| port | sup | call_started, estimate 175 | return |
| api | port | three text deltas, 46 chars | return |
| port | sup | estimate reaches 191 | return |
| sup | api | abort mid-generation | emphasis |
| port | sup | aborted, partial text kept | return |

A **partial artifact** is the output kept from a generation that was stopped before it finished.[](source:l09-partial)

| Part | What the lesson measured |
| --- | --- |
| 0009 Part E | The job ended `over_budget` at 191 tokens against a ceiling of 190. It kept 46 of 82 characters.[](source:l09-moments)[](source:l09-partial) |
| 0009 Part F | A 2400 ms deadline ended the job at 2424 ms, with 24 characters kept.[](source:l09-partial) |
| 0010 Part G | The gate answered `auto` for one call and `hold` for the other. The scripted operator denied the held call, and the job landed.[](source:l10-levels) |
| 0010 Part H | The denied run cost 229 tokens and the approved run cost 221. The two second requests differ in one block.[](source:l10-port) |
| 0010 Part I | An approver that never answers met a 2000 ms deadline. The job ended `out_of_time` at about 2018 ms.[](source:l10-race) |
| 0011 Part J | The audit job wrote 8 trace lines, and its report stayed at 217 tokens.[](source:l11-trace) |
| 0011 Part K | A tampered ledger field was refused at line 7. The missing `job_ended` showed where the run was cut.[](source:l11-boundary) |
| 0011 Part L | Run 1 ended at 183 tokens after two calls. Run 2 resumed as call 3 and landed at 335 tokens.[](source:l11-resume) |

The file format of the trace is **JSON Lines**, which holds one complete JSON value per line.[](source:l11-trace)

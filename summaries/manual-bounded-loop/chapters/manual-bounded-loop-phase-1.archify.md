# Phase 1: The manual bounded loop {#manual-bounded-loop-phase-1}

Phase 1 builds the job supervisor by hand. The model sits behind an interface that Hermes owns, a parsed TaskSpec decides whether a job runs, and the spec's own fields bound the loop.[](source:l06-port)[](source:l07-schema)[](source:loop-bounds)

- Every failure of a model call reaches the supervisor as a value, so the supervisor classifies it with a `switch` and no `try`.[](source:sup05)
- A bad spec file is refused before any request leaves the process.[](source:l07-refusal)
- Each tool call gets one decision from the spec, and a held call waits only as long as the job's bounds allow.[](source:gate-fn)[](source:race)

@answer scope="Lessons 0006 to 0010 · labs 05, 06 and 07"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source port05 title="gateway.ts: the port's types" path=hermes-sdk-lab/05-model-gateway/src/gateway.ts lines=17:67
@source fake05 title="fake-gateway.ts: FakeModelGateway" path=hermes-sdk-lab/05-model-gateway/src/fake-gateway.ts lines=16:45
@source adapter05 title="anthropic-gateway.ts: the three translations" path=hermes-sdk-lab/05-model-gateway/src/anthropic-gateway.ts lines=58:128
@source classify05 title="anthropic-gateway.ts: classifyFailure" path=hermes-sdk-lab/05-model-gateway/src/anthropic-gateway.ts lines=137:194
@source sup05 title="supervisor.ts: superviseOneCall" path=hermes-sdk-lab/05-model-gateway/src/supervisor.ts lines=26:74
@source partc05 title="Lab 05 main.ts: Part C, the fake with no wire" path=hermes-sdk-lab/05-model-gateway/src/main.ts lines=79:108
@source l06-port title="Lesson 0006: the port and its two runtime values" path=lessons/0006-the-model-gateway.html lines=68:125
@source l06-arrow title="Lesson 0006: dependency inversion, counted in imports" path=lessons/0006-the-model-gateway.html lines=128:141
@source l06-adapter title="Lesson 0006: the adapter and the failures it classifies" path=lessons/0006-the-model-gateway.html lines=144:181
@source l06-fake title="Lesson 0006: the fake and the provider decision" path=lessons/0006-the-model-gateway.html lines=200:223
@source l12-standins title="Lesson 0012: what each stand-in proves" path=lessons/0012-offline-by-construction.html lines=30:46
@source spec06 title="task-spec.ts: TaskSpecSchema, its two types and admitTaskSpec" path=hermes-sdk-lab/06-taskspec/src/task-spec.ts lines=40:134
@source parts06 title="Lab 06 main.ts: Parts A to C" path=hermes-sdk-lab/06-taskspec/src/main.ts lines=46:139
@source l07-schema title="Lesson 0007: a schema for the work" path=lessons/0007-the-taskspec-is-a-contract.html lines=62:130
@source l07-refusal title="Lesson 0007: the refusal costs nothing" path=lessons/0007-the-taskspec-is-a-contract.html lines=132:175
@source l07-rounds title="Lesson 0007: the rule no single field can carry" path=lessons/0007-the-taskspec-is-a-contract.html lines=178:207
@source gate-fn title="approval.ts: gateToolCall and ApprovalPort" path=hermes-sdk-lab/07-tool-loop/src/approval.ts lines=24:48
@source race title="supervisor.ts: raceBounds" path=hermes-sdk-lab/07-tool-loop/src/supervisor.ts lines=96:114
@source gate-loop title="supervisor.ts: the gate inside runTask" path=hermes-sdk-lab/07-tool-loop/src/supervisor.ts lines=383:466
@source loop-bounds title="supervisor.ts: one controller and the three moments" path=hermes-sdk-lab/07-tool-loop/src/supervisor.ts lines=215:351
@source loop-exit title="supervisor.ts: the call cap and the cleared timer" path=hermes-sdk-lab/07-tool-loop/src/supervisor.ts lines=468:475
@source estimate title="supervisor.ts: the token estimate" path=hermes-sdk-lab/07-tool-loop/src/supervisor.ts lines=89:94
@source partl title="Lab 07 main.ts: Part L, resume from the trace file" path=hermes-sdk-lab/07-tool-loop/src/main.ts lines=420:462

## What sits between the supervisor and the model? {#manual-bounded-loop-phase-1-90902968}

A **port** is an interface the caller owns, written in the caller's own words. Lab 05's port is `ModelGateway`, with one method, `complete`.[](source:port05)[](source:l06-port)

@architecture id=gateway-imports title="Who imports whom in lab 05"
| sup | supervisor.ts | backend |
| port | gateway.ts | security |
| adapter | anthropic-gateway.ts | backend |
| fake | fake-gateway.ts | backend |
| sdk | Anthropic SDK | external |
| sup > port | imports |
| adapter > port | implements | dashed |
| fake > port | implements | dashed |
| adapter > sdk | imports |

**Dependency inversion** turns the import arrow around at the boundary. The supervisor imports only `gateway.ts`, and the SDK package name appears in the adapter and the wiring alone.[](source:l06-arrow)[](source:sup05)

An **adapter** is a class that implements a port by translating one concrete dependency into the port's words. `AnthropicModelGateway` makes three translations.[](source:adapter05)[](source:l06-adapter)

| Translation | What crosses, and in which words |
| --- | --- |
| The call goes down | `ModelCall` becomes the SDK's request object. The model id arrives as constructor input. |
| The reply comes up | `WireReplySchema.safeParse` checks the reply, then `end_turn` becomes `completed`. |
| Failures come up as data | `classifyFailure` turns SDK error classes into a `GatewayFailure` value, and rethrows anything else. |

The adapter rethrows an error it cannot classify, because a bug must reach the caller.[](source:classify05) A drifted reply ends as `gave_up` with a ledger of 0, where exercise 04 once booked "1142".[](source:l06-adapter)

A **fake** is a working implementation of a port that answers from a script. `FakeModelGateway` records each call and throws when its script runs out.[](source:fake05) Part C runs the same supervisor against it with the mock stopped, in 0.6 ms for two calls.[](source:partc05)[](source:l06-fake) A fake proves the supervisor's decisions, but it never runs the adapter, so it proves no wire spelling.[](source:l12-standins)

## How does a TaskSpec refuse work before a token is spent? {#manual-bounded-loop-phase-1-2d032c11}

A **TaskSpec** is Hermes's schema for one unit of work, written before any model call. Lab 06 declares it once in Zod as `TaskSpecSchema`.[](source:spec06)[](source:l07-schema)

The schema has two static types, because `.default()` fills a missing key. `TaskSpecInput` describes a spec file, and `TaskSpec` describes an admitted value. Part A reads a file with five keys and admits a spec with seven.[](source:spec06)[](source:l07-schema)

An **admissibility check** is the parse that decides whether Hermes may dispatch a job. In lab 06 it is `admitTaskSpec`, which returns the admitted spec or a list of reasons.[](source:spec06)[](source:l07-refusal)

@workflow id=spec-admission title="How a spec file reaches the loop"
| file | Spec file bytes | external |
| json | JSON.parse | backend |
| fields | Every field valid? | backend |
| rule | Ceiling rule holds? | backend |
| spec | Admitted TaskSpec | database |
| refused | Rejections, zero calls | external |
| file > json | |
| json > fields | |
| fields > rule | yes |
| fields > refused | no |
| rule > spec | yes |
| rule > refused | no |

A **refinement** is a schema rule that runs after every field's type passes. Lab 06's refinement refuses a `maxTokens` above `costCeilingTokens` and reports the issue at the `maxTokens` path.[](source:spec06)[](source:l07-rounds)

A file that breaks a field and the ceiling rule reports the field issue alone. The refinement never runs in that case, so the file is refused twice, in two rounds.[](source:l07-rounds)

Part B refuses two bad files, and the fake's `calls` array stays empty. The mock's request counter agrees. No request reached the server.[](source:parts06)[](source:l07-refusal) The function `runTask` asks for a `TaskSpec`, so a caller that skips the check fails to compile.[](source:l07-refusal)

## How does the supervisor decide each tool call? {#manual-bounded-loop-phase-1-09642fdc}

An **approval gate** is a check that holds a permitted tool call until an operator decides. In lab 07 it is the function `gateToolCall`, which reads two spec lists and returns one of three answers.[](source:gate-fn)

@workflow id=gate-decision title="One decision per tool call"
| call | Tool call from the reply | external |
| gate | gateToolCall | backend |
| refused | Refused result | database |
| race | Decision or bound first? | backend |
| run | runTool | backend |
| denied | Denied result | database |
| ended | Job ends | database |
| call > gate | |
| gate > refused | not_permitted |
| gate > race | hold |
| gate > run | auto |
| race > run | approved |
| race > denied | denied |
| race > ended | bound fired |

The operator sits behind a second port, `ApprovalPort`, with one method that resolves to `"approved"` or `"denied"`.[](source:gate-fn) The wiring decides who answers.

**Default deny** is the rule that refuses whatever a policy does not permit. When no approver is wired, `runTask` records the verdict `no_channel` and answers the model with a failed tool result.[](source:gate-loop)

A held call waits inside `raceBounds`. The function listens to the job's abort signal, so the wait ends when a bound fires, even if the operator never answers.[](source:race) A denial travels back to the model as a failed result, and the loop continues.[](source:gate-loop)

## How does `runTask` keep a job bounded? {#manual-bounded-loop-phase-1-e1fcdde6}

`runTask` arms one `AbortController` per job. A timer fires it at the spec's `deadlineMs`, and `AbortSignal.any` merges it with the operator's own signal.[](source:loop-bounds)

| Moment | What `runTask` checks |
| --- | --- |
| Before a call | It returns `over_budget` when the ledger has reached `costCeilingTokens`. |
| During a call | It adds booked spend, the call's input tokens and an output estimate. At the ceiling, it aborts the generation. |
| After a call | It adds the reply's true input and output counts to the ledger. |
| After the last allowed call | It returns `gave_up` when the model still wants a tool after `maxModelCalls`. |

The estimate divides streamed characters by three. Text averages about four characters per token, so the estimate errs high and stops a generation early.[](source:estimate)

An aborted call returns its partial text. The supervisor knows which bound fired, so it reports `over_budget`, `out_of_time` or `gave_up`.[](source:loop-bounds) Every exit clears the deadline timer.[](source:loop-exit)

Part L runs the loop twice. Run 1 stops at the deadline, and run 2 starts from a resume point rebuilt from run 1's trace file, not from run 1's report.[](source:partl)

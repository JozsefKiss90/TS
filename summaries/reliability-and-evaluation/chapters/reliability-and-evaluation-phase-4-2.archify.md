# Phase 4: Reliability and evaluation (part 2) {#reliability-and-evaluation-phase-4-2}

Lesson 0022 prices a run from its trace, and lesson 0023 sends the same spans through OpenTelemetry. The spans read back from the exporter equal lab 14's on all seven recordings. ADR 0002 therefore adopts OTLP as the export format and keeps the trace as the record.[](source:l22-agree)[](source:l23-moved)[](source:adr2)

- The trace holds times and token counts, but no model, no pack tokens and no alert call.[](source:l22-questions)
- The library adds ids, parent links, a time format and an export, and decides nothing about cost.[](source:l23-moved)
- The read-back is a second route to the same objects, so a dropped or renamed field shows as a difference.[](source:o15-readback)

@answer scope="Lessons 0022 and 0023 · lab 15 · cost from the trace, OpenTelemetry and ADR 0002"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source l22-questions title="Lesson 0022, section 1: the trace already holds most of the cost" path=lessons/0022-what-the-run-cost.html lines=30:61
@source l22-spans title="Lesson 0022, section 2: lines pair into spans" path=lessons/0022-what-the-run-cost.html lines=63:147
@source l22-agree title="Lesson 0022, section 3: the sums must agree with the record" path=lessons/0022-what-the-run-cost.html lines=149:185
@source l22-alert title="Lesson 0022, section 4: the pack's share, and the call that crossed 80%" path=lessons/0022-what-the-run-cost.html lines=187:217
@source l23-intro title="Lesson 0023, section 1: the library meets work you already did" path=lessons/0023-opentelemetry-evaluated.html lines=29:58
@source l23-path title="Lesson 0023, section 2: from TracerProvider to an exported span" path=lessons/0023-opentelemetry-evaluated.html lines=60:127
@source l23-moved title="Lesson 0023, section 3: what moved, and what did not" path=lessons/0023-opentelemetry-evaluated.html lines=129:190
@source l23-decision title="Lesson 0023, section 4: the decision" path=lessons/0023-opentelemetry-evaluated.html lines=192:217
@source adr2 title="ADR 0002: adopt OTLP as the export format, keep the trace as the record" path=docs/adr/0002-adopt-otlp-as-the-export-format.md lines=1:77
@source o15-main title="main.ts: the lab 15 commands" path=hermes-sdk-lab/15-opentelemetry/src/main.ts lines=1:78
@source o15-test title="export-run.test.ts: the export, tested against lab 14" path=hermes-sdk-lab/15-opentelemetry/tests/export-run.test.ts lines=1:224
@source o15-readback title="read-back.ts: OpenTelemetry spans back to lab 14's shape" path=hermes-sdk-lab/15-opentelemetry/src/read-back.ts lines=1:144

## What does the trace say about cost, and what must come from outside? {#reliability-and-evaluation-phase-4-169396b9}

Lab 07's supervisor writes one JSON line per event, and every line carries `at` in epoch milliseconds. Each reply line carries the provider's token counts. The last line, `job_ended`, carries the job's totals.[](source:l22-questions)

| Question | In the trace? |
| --- | --- |
| How long did call 2 take? | Yes. The reply's `at` minus the `at` of `call_started` for the same call.[](source:l22-questions) |
| How many tokens did call 2 use? | Yes. The reply line holds the input and output counts. |
| What did call 2 cost in dollars? | No. No line names a model, so the price and the model come from outside. |
| What did a cut-off call use? | Partly. Only `tokensSpent` in `job_ended` holds it. |
| How many tokens did the pack add? | No. The `evidence_used` line records characters, not tokens. |
| Which call crossed 80% of the ceiling? | No. The alert is a string in `job_ended.notes`, with no call number. |

A **span** is one timed step of a run: when it started, when it ended, and what it used. A **cost report** is the time, tokens and dollars of one run, step by step, computed from its trace file.[](source:l22-spans)

| Recording | Sum of spans | `job_ended` | Dollars as `claude-opus-4-8` |
| --- | --- | --- | --- |
| `audit-atlas` | 217 | 217 | $0.002765[](source:l22-agree) |
| `tight-budget` | 65 plus a remainder of 126 | 191 | $0.004315 at most |
| `tight-deadline` | 65 plus a remainder of 118 | 183 | $0.004115 at most |
| `tight-deadline-resume` | 183 carried plus 152 | 335 | $0.001600 for this run |
| `audit-atlas-grounded` | 494 | 494 | $0.004150 |
| `audit-atlas-bare` | 236 | 236 | $0.002860 |
| `parked-audit` | 80 | 80 | $0.000800 |

The cut-off call of the tight budget shows "$0.003150 at most". That is more than the completed call 2 of `audit-atlas`, which cost $0.001600, because the whole remainder is priced at the output rate.[](source:l22-agree)

The parked audit's tool span lasts 6,803 ms, and a human decision takes 6,802 ms of it. The wait therefore gets its own number, `heldMs`.[](source:l22-spans)

A **budget alert** is a note that a job's spend has reached 80% of its ceiling, before the ceiling stops it. The tight budget's ceiling is 190 tokens, so its alert line is 152.[](source:l22-alert)

@workflow id=alert-placement title="Where the tight budget's alert lands"
| start | Job starts, ceiling 190 | backend | source:l22-alert |
| c1 | Call 1, total 65 | backend |
| c2 | Call 2, total 191 | backend |
| ended | Job ends over budget | external |
| alert | Alert at call 2 | security |
| start > c1 | |
| c1 > c2 | |
| c2 > ended | |
| c2 > alert | first total over 152 |

The note in `job_ended` says only "estimated spend passed 80% of 190". The report adds each call's tokens in order, and call 2 is the first total to reach 152.[](source:l22-alert)

Lesson 0016 measured the pack by pairing two runs. The grounded inputs, 162 and 248, are 129 above the bare ones, 33 and 119. The estimate from 509 characters is 128.[](source:l22-alert)

## What did OpenTelemetry add, and what did ADR 0002 decide? {#reliability-and-evaluation-phase-4-4c58172d}

**OpenTelemetry** is a vendor-neutral standard for traces, with an SDK per language. Lab 15 hands lab 14's spans to it and reads them back. Any difference is a field the library dropped or changed.[](source:l23-intro)

An **exporter** is the SDK object that receives ended spans and sends them somewhere. **OTLP** is OpenTelemetry's wire format for sending spans to a trace viewer.[](source:l23-intro)

A **semantic convention** is a published list of attribute names and values, so that viewers read one span the same way.[](source:l23-intro)

| Word | In this course | In OpenTelemetry |
| --- | --- | --- |
| trace | The JSON Lines file of one job's events[](source:l23-intro) | The spans that share one `traceId` |
| span | Lab 14's `ModelSpan` or `ToolSpan`, computed from two lines | An object with ids, a parent, times and attributes |
| event | One trace line, such as `reply` | A named, timed note inside a span, from `addEvent` |

@workflow id=two-routes title="One trace file, two routes to the same spans"
| file | Trace file | database | source:l23-path |
| report | costReport, lab 14 | backend |
| export | exportRun | backend |
| tracer | Tracer | backend |
| processor | Span processor | backend |
| memory | In-memory exporter | database |
| back | readBack | backend |
| same | Equal to lab 14? | security |
| file > report | |
| report > export | |
| export > tracer | |
| tracer > processor | |
| processor > memory | |
| memory > back | |
| back > same | |

The interface lives in `@opentelemetry/api`, and the work lives in the SDK. With no SDK registered, the tracer of the API records nothing, and its span id is sixteen zeros.[](source:l23-path)

| Layer | Moved into the library? |
| --- | --- |
| Span and trace ids | Yes. They are random and new on every export.[](source:l23-moved) |
| Parent links | Yes, from the context passed to `startSpan`. |
| Time format | Yes, as seconds and nanoseconds. Rounded to the second, seven read-backs fail. |
| Export | Yes: the span processor, the exporter and the OTLP body. |
| Which lines make a step | No. `exportRun` calls `costReport` first. |
| Dollars, remainder and the alert's call | No. The alert becomes a span event at call 2. |
| The record | No. Ids differ per export, so an export cannot replace the trace file. |

Every `gen_ai.*` name has the upstream status Development, so a rename can arrive without a major version. Lab 15 keeps all the names as strings in `conventions.ts`.[](source:l23-moved)

An **ADR** is a short file that records one design decision: the options, the evidence, the choice, and when to revisit it.[](source:adr2)

| Option | What the measurements say |
| --- | --- |
| Adopt as the export format | Chosen. Lossless on seven runs, 147 code lines, and Phoenix, the trace viewer Hermes OS names, reads OTLP.[](source:l23-decision) |
| Wrap behind a port | Rejected. `CostReport` is already Hermes's own type, and the API package already separates calling code from the SDK. |
| Skip | Rejected. Phoenix would need a custom importer for lab 14's report. |

Four pinned packages bring five more. Three of those come from `otlp-transformer`, which calls itself internal and experimental. The loop itself imports none of them.[](source:adr2)

The ADR names its next review. One trigger is a stable status for the conventions. The others are a need for spans during a run, and Phoenix wired to the loop.[](source:adr2)

## What do lab 15's command and tests check? {#reliability-and-evaluation-phase-4-445a2aad}

Lab 15 needs no model, no mock and no network. Its spans are lab 14's, emitted with the recorded times into an in-memory exporter.[](source:o15-main)

| Command | What it does |
| --- | --- |
| `pnpm job` | Exports all seven recordings, reads them back and compares them with lab 14. It exits 1 when any run differs.[](source:o15-main) |
| `pnpm job --otlp <trace.jsonl>` | Prints the OTLP JSON body for one trace file. It never sends it. |

For each recording, the command also prints the span count, the trace id, and the body's size beside the trace file's size.[](source:o15-main)

@architecture id=span-parents title="One root span, every step its child"
| job | Job span | backend | source:o15-test |
| model | Model call span | backend |
| tool | Tool span | backend |
| job > model | parent |
| job > tool | parent |

| Test | Result |
| --- | --- |
| All seven recordings, read back | Each span and each job field equals lab 14's.[](source:o15-test) |
| Ids and parents | One root and one `traceId` per run. Every other span has the root as its parent. |
| Two exports of `audit-atlas` | Two different trace ids, so ids are not part of the record. |
| The job span of `audit-atlas` | 2,671 ms, with the totals and the outcome `landed` as attributes. |
| Call 1 of `audit-atlas` | A client span named `chat claude-opus-4-8`, with 23 input tokens, 42 output tokens and 1,165 micro-dollars. |
| Call 2 of `tight-budget` | No usage attributes. It carries 126 tokens with the source `remainder`. |
| The same call's alert | One event, `hermes.budget_alert`, at the span's end, with 191 tokens, marked estimated. |
| No SDK registered | The run still reports, and a probe span's id is sixteen zeros. |
| A span ended with no time | It ends at the current time, not when the step ended. |
| The OTLP body | Four spans, the scope `hermes`, and start times in nanoseconds. The service is `hermes`, not a path. |

## How does `readBack` rebuild lab 14's spans? {#reliability-and-evaluation-phase-4-c9395189}

The comparison test needs two independent routes to the same objects. Lab 14's `costReport` is one route. The other is `readBack`, which rebuilds each span from nothing but what the exporter holds.[](source:o15-readback)

@workflow id=read-back title="How readBack answers"
| root | Root job span found? | security | source:o15-readback |
| none | No root, refused | external |
| sort | Sort steps by start | backend |
| kind | Client span? | security |
| model | Rebuild a model span | backend |
| tool | Rebuild a tool span | backend |
| root > none | no |
| root > sort | yes |
| sort > kind | |
| kind > model | yes |
| kind > tool | no |

The root is the span named `invoke_workflow hermes_job` that has no parent. The sort is stable, so steps that start in the same millisecond keep the report's order.[](source:o15-readback)

| Lab 14 field | Read from |
| --- | --- |
| `startedAt`, `endedAt`, `ms` | The span's start, end and duration, as seconds and nanoseconds turned into milliseconds[](source:o15-readback) |
| `inputTokens`, `outputTokens` | `gen_ai.usage.*`, or null when the attribute is absent |
| `tokens`, `source`, `microUsd` | `hermes.*` attributes. A source other than `reply` or `remainder` throws. |
| `tool`, `id` | `gen_ai.tool.name` and `gen_ai.tool.call.id` |
| `decision` | `hermes.gate.decision`. An unknown decision throws. |
| `failed` | True when the span's status is the error status |
| The job's `alert` | The one event named `hermes.budget_alert`, on whichever span holds it |

The conversion from seconds and nanoseconds is exact for whole milliseconds. A helper throws when an attribute has the wrong type, and `readBack` returns that message as the reason.[](source:o15-readback)

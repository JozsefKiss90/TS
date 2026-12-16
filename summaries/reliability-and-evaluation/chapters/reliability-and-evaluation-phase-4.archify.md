# Phase 4: Reliability and evaluation {#reliability-and-evaluation-phase-4}

Phase 4 computes every claim about a run from its trace file. Lab 14 prices each step and lands each run's output. Lab 16 freezes a benchmark and refuses any change that fails a trial the baseline passed.[](source:a14-cost)[](source:a14-landing)[](source:a16-gate)

- `costReport` is pure, so one trace always gives one bill, and `agrees` checks that bill against `job_ended`.[](source:a14-cost)
- `landTrace` writes `cost-report.json` first and `artifact.json` last, so a reader never opens a half-landed run.[](source:a14-landing)
- `gate` compares failures by task, seed and grader, so a swap that keeps the pass count is still refused.[](source:a16-gate)

@answer scope="Lessons 0022 to 0027 · labs 14, 15 and 16 · landing, cost reports, prices and the gate"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source a14-artifact title="artifact.ts: the artifact schema and buildArtifact" path=hermes-sdk-lab/14-reliability/src/artifact.ts lines=21:134
@source a14-landing title="landing.ts: writeAtomic, landTrace and readArtifact" path=hermes-sdk-lab/14-reliability/src/landing.ts lines=1:94
@source a14-runland title="run-and-land.ts: one run, landed however it ends" path=hermes-sdk-lab/14-reliability/src/run-and-land.ts lines=1:56
@source a14-landing-test title="landing.test.ts: seven recordings land, and a kill tears nothing" path=hermes-sdk-lab/14-reliability/tests/landing.test.ts lines=110:256
@source a14-live-test title="landing.test.ts: live runs through runAndLand" path=hermes-sdk-lab/14-reliability/tests/landing.test.ts lines=258:355
@source a16-runner title="runner.ts: run, land, read back, grade" path=hermes-sdk-lab/16-benchmark/src/runner.ts lines=90:128
@source a14-types title="cost-report.ts: ModelSpan, ToolSpan and CostReport" path=hermes-sdk-lab/14-reliability/src/cost-report.ts lines=17:105
@source a14-cost title="cost-report.ts: costReport pairs the lines" path=hermes-sdk-lab/14-reliability/src/cost-report.ts lines=123:281
@source a14-cost-test title="cost-report.test.ts: hand-worked numbers on the recordings" path=hermes-sdk-lab/14-reliability/tests/cost-report.test.ts lines=1:172
@source a15-export title="export-run.ts: the same spans through a tracer" path=hermes-sdk-lab/15-opentelemetry/src/export-run.ts lines=1:129
@source a14-main title="main.ts: the lab 14 commands" path=hermes-sdk-lab/14-reliability/src/main.ts lines=1:100
@source a14-prices title="prices.ts: the pinned price table" path=hermes-sdk-lab/14-reliability/src/prices.ts lines=1:37
@source a16-bench-main title="main.ts: pnpm bench" path=hermes-sdk-lab/16-benchmark/src/main.ts lines=1:59
@source a16-gate-main title="gate-main.ts: pnpm gate" path=hermes-sdk-lab/16-benchmark/src/gate-main.ts lines=1:110
@source a16-benchmark title="benchmark.ts: the hash and the baseline schema" path=hermes-sdk-lab/16-benchmark/src/benchmark.ts lines=1:107
@source a16-gate title="gate.ts: the regression gate" path=hermes-sdk-lab/16-benchmark/src/gate.ts lines=1:85
@source a16-promote title="promote.ts: the only way the baseline moves" path=hermes-sdk-lab/16-benchmark/src/promote.ts lines=1:96
@source a16-gate-test title="gate.test.ts: hash, gate and promotion tests" path=hermes-sdk-lab/16-benchmark/tests/gate.test.ts lines=62:234

## What does one run leave on disk, and when? {#reliability-and-evaluation-phase-4-7b987d1b}

An **artifact** is the folder one run leaves under `artifacts/<run>/`: its output, its status, and links to its trace and cost report. The function `buildArtifact` computes it from the trace events alone. It reads no clock, so the same trace always gives the same bytes.[](source:a14-artifact)

@workflow id=landing-order title="How landTrace lands one trace file"
| read | Read the trace file | database | source:a14-landing |
| parsed | Every line parses? | security |
| refuse | Land nothing | external |
| build | Build the artifact | backend | source:a14-artifact |
| cost | Write the cost report | backend |
| art | Write artifact.json | backend |
| read > parsed | |
| parsed > refuse | no |
| parsed > build | yes |
| build > cost | |
| cost > art | last |

The status takes one of the two terminal words of Hermes OS, `done` or `failed`. The end of the record decides it.[](source:a14-artifact)

| How the record ends | What the artifact says |
| --- | --- |
| No `job_ended` line | `failed`, with outcome null and no output. A crash or a kill loses any text that was still in memory.[](source:a14-artifact) |
| `job_ended` with an outcome other than `landed` | `failed`, with the `partialText` that `job_ended` kept, if there is one. |
| `landed`, with a completed reply | `done`. The output is the last completed reply. |
| `landed`, with no completed reply | `failed`, with the reason `landed with no completed reply`. |

A **partial artifact** is the output kept from a generation that was stopped before it finished. The artifact marks it with `partial: true`.[](source:a14-artifact)

An **atomic write** is a write to a temporary file, then a rename over the target, so no reader sees a half-written file. Lab 14's `landTrace` writes `cost-report.json` first and `artifact.json` last. Its reader, `readArtifact`, opens only `artifact.json`, so a folder without it has not landed.[](source:a14-landing)

`runAndLand` appends each event to the trace file as it happens. It lands the file when the run returns or throws. A run that throws lands first, and then its error reaches the caller.[](source:a14-runland)

A **parked run** is a run stopped at a node by its handler, with no process holding it. It has not ended, so `runAndLand` lands nothing for it.[](source:a14-runland)

| Test | Result |
| --- | --- |
| All seven recordings | Each lands with `agrees` true. `tight-budget` and `tight-deadline` land `failed`, with 46 and 24 characters of partial text.[](source:a14-landing-test) |
| A trace with no `job_ended` | Lands `failed`, with no outcome and no output. |
| The second write dies | `cost-report.json` exists and `readArtifact` refuses. A second landing from the trace completes the folder. |
| A live run gives up, or lacks evidence | Lands `failed`, with outcome `gave_up` or `no_evidence`.[](source:a14-live-test) |
| The approver throws | Lands `failed` with no output, and the error still reaches the caller. |
| The run parks | Nothing lands. After `answerParked` and `resumeJob`, the run lands `done` with two calls. |

Lab 16's `runOnce` calls `runAndLand`, then reads the artifact and the trace back from disk. The graders see only what landed.[](source:a16-runner)

## What does a cost report hold? {#reliability-and-evaluation-phase-4-007b04e7}

A **span** is one timed step of a run: when it started, when it ended, and what it used. Lab 14 has two kinds, `ModelSpan` and `ToolSpan`.[](source:a14-types)

| Field | `ModelSpan` | `ToolSpan` |
| --- | --- | --- |
| Opens at | `call_started`[](source:a14-types) | `gate` |
| Closes at | `reply`, or `job_ended` for a cut-off call | `tool_result` |
| Counts | Input and output tokens, micro-dollars, `requestId` | The gate's decision, `heldMs`, `failed` |
| Estimated part | `source: "remainder"` for a cut-off call, and `pack.tokens` | None |

A **cost report** is the time, tokens and dollars of one run, step by step, computed from its trace file. `CostReport` holds the spans, the computed totals, and `job_ended`'s own figures as `recorded`.[](source:a14-types)

The flag `agrees` is true only when the computed calls and tokens equal the recorded ones. The field `carried` holds what an earlier run spent, when this run resumed it.[](source:a14-types)

A **budget alert** is a note that a job's spend has reached 80% of its ceiling, before the ceiling stops it. The field `alertThreshold` is that 80% in tokens. The field `alert` names the call after which spend first reached it.[](source:a14-types)

`wallMs` runs from `job_started` to `job_ended`. The spans do not cover all of it, because the loop's own bookkeeping fills the gaps.[](source:a14-types)

The pack's tokens come from its characters. `CHARS_PER_TOKEN` is 4, the counting rule of the mock, so a real tokenizer gives a different number.[](source:a14-types)

## How does `costReport` turn trace lines into spans? {#reliability-and-evaluation-phase-4-de9a0e54}

`costReport` reads the events once, in order. It reads no clock and no file, and the same events always give the same report.[](source:a14-cost)

@workflow id=span-pairing title="Which line closes which span"
| start | Call started | backend | source:a14-cost |
| reply | Reply line written? | security |
| model | Span with provider counts | backend |
| cut | Span with the remainder | external |
| gate | Gate decision | backend |
| result | Tool result | backend |
| tool | Tool span | backend |
| start > reply | |
| reply > model | yes |
| reply > cut | no |
| gate > result | oldest open gate |
| result > tool | |

A `tool_result` closes the oldest open gate for the same tool. The gate line has no tool-call id, so order is the only join.[](source:a14-cost)

An `approval` line marks the oldest held gate for that tool. The field `heldMs` is the wait from the gate to that verdict, and it sits inside `ms`.[](source:a14-cost)

A call with no reply line was cut off when the job ended. The last such call books the remainder: `tokensSpent`, minus carried tokens, minus every reply's tokens.[](source:a14-cost)

The remainder has no input and output split. `costReport` prices it at the output rate, which gives an upper bound.[](source:a14-cost)

A remainder below zero is booked as zero. The totals then miss the record, and `agrees` turns false. On a run with a legal remainder the token totals match by construction.[](source:a14-cost)

The alert check adds model spans to the carried tokens, in order. The first call at or above the threshold gets the alert. The alert is marked `estimated` when that call is a remainder.[](source:a14-cost)

**OpenTelemetry** is a vendor-neutral standard for traces, with an SDK per language. Lab 15's `exportRun` calls `costReport` and pairs no lines itself.[](source:a15-export)

| `exportRun` emits | From the cost report |
| --- | --- |
| One job span | The totals, `agrees`, the outcome and the carried counts, as attributes.[](source:a15-export) |
| One span per model call | The recorded start and end times. A cut-off call carries `hermes.tokens` and no `gen_ai.usage.*` attribute. |
| One span per tool step | The decision and `heldMs`. A failed tool sets the error status. |
| A span event | The alert, on the call that crossed the threshold. |

Every `end()` passes the recorded time. A span with no end time would end at `Date.now()`, the moment of export.[](source:a15-export)

## Which commands read a trace in lab 14? {#reliability-and-evaluation-phase-4-895f78e4}

Lab 14's commands need no model, no mock and no network. Each number comes from a trace line or from arithmetic on trace lines.[](source:a14-main)

| Command | What it does |
| --- | --- |
| `pnpm job` | Prints one cost report for each of the seven recordings.[](source:a14-main) |
| `pnpm job --cost-report <trace.jsonl>` | Prints one report. It exits 0 only when the report agrees with `job_ended`. |
| `--model claude-opus-5-5` | Prices with that row of the table. An unknown model is a usage error. |
| `pnpm job --land` | Lands all seven recordings under `artifacts/`. It exits 1 when any landing is refused. |
| `pnpm job --land <trace.jsonl>` | Lands one trace file. |

The command reads the file through lab 07's `parseTrace`. A line that the parse refuses stops the report, because a bill with a skipped line disagrees with the record and gives no reason.[](source:a14-main)

The `artifacts/` folder is ignored by git, like `traces/`. Lab 14 writes the files and never commits them.[](source:a14-main)

## Which price applies, and what does `pnpm gate` run first? {#reliability-and-evaluation-phase-4-272fe55f}

The price table is pinned in code and never fetched. It stores integer micro-dollars per token, so $5 per million tokens is 5.[](source:a14-prices)

| Model | Input | Output |
| --- | --- | --- |
| `claude-opus-4-8` | 5 micro-dollars per token[](source:a14-prices) | 25 |
| `claude-opus-5-5` | 4 | 20 |

Integer sums are exact, so the per-step totals compare with `===`. Dollars stored as floating-point numbers would not allow that.[](source:a14-prices)

The trace records no model id. The model is the caller's claim, and the default is `claude-opus-4-8`, from a table cached on 2026-10-06.[](source:a14-prices)

`pnpm bench` runs the real loop on every golden task, or one defect with `--defect`, or all of them with `--all`. Each run writes `runs/<loop>/scorecard.json`.[](source:a16-bench-main)

@workflow id=gate-command title="What pnpm gate does, in order"
| admit | Task file admitted? | security | source:a16-gate-main |
| usage | Usage error, exit 2 | external |
| hash | Hash the benchmark | backend |
| same | Same hash as baseline? | security |
| refuse | Refused, exit 1 | external |
| trials | Run n trials per task | backend |
| verdict | Any new failure? | security |
| pass | Passed, exit 0 | backend |
| admit > usage | no |
| admit > hash | yes |
| hash > same | |
| same > refuse | no |
| same > trials | yes |
| trials > verdict | |
| verdict > refuse | yes |
| verdict > pass | no |

A changed benchmark is refused before any trial runs, because it has no comparable score. Both commands price with `PRICES[DEFAULT_MODEL]`.[](source:a16-gate-main)

## What does the gate compare, and how does the baseline change? {#reliability-and-evaluation-phase-4-8ecfa7ba}

A **benchmark** is a fixed set of stored test cases, their recordings, and the trial counts n and k, named and hashed. The function `benchmarkHash` runs sha256 over the task file, then over each recording it names.[](source:a16-benchmark)

The hash reads CRLF as LF, because git on Windows may write CRLF. A changed weight or a new recording therefore makes a different benchmark.[](source:a16-benchmark)

A **baseline** is the committed scorecard that every later change to the loop is compared with. `BaselineSchema` is strict. It keeps each task's failed seeds and graders, names its ADR, and holds no clock.[](source:a16-benchmark)

A **regression** is a trial failure that the baseline does not list, with the same task, seed and grader. A **regression gate** is a check that refuses a change to the loop when its scorecard has a regression.[](source:a16-gate)

| `gate` checks, in order | Refusal |
| --- | --- |
| The hash equals the baseline's | `benchmark_changed`, before any trial is compared[](source:a16-gate) |
| `n` and `k` equal the baseline's | `counts_changed` |
| The task ids match, in order | `tasks_changed` |
| Each failed grader is one the baseline lists | One `regression` per new task, seed and grader |

A pass reports each listed failure that no longer fails as `fixed`. The baseline does not move.[](source:a16-gate)

A test keeps the pass count at 3 of 4, but seed 2 fails where seed 4 failed before. The gate refuses it as a regression on seed 2.[](source:a16-gate-test)

A **promotion** is the act that replaces the baseline. It needs ten consecutive clean runs and an ADR that names the benchmark's hash, with the status line `accepted`.[](source:a16-promote)

@workflow id=promotion title="How promote decides"
| signed | ADR signed for this hash? | security | source:a16-promote |
| stop | Refused at 0 runs | external |
| run | Run the whole benchmark | backend |
| clean | No regression, same bytes? | security |
| fail | Refused, clean runs counted | external |
| write | Return the new baseline | backend |
| signed > stop | no |
| signed > run | yes |
| run > clean | |
| clean > fail | no |
| clean > write | ten in a row |

A clean run has no regression against the current baseline and writes the same scorecard bytes as run 1. On a fake model, the same bytes show that no state leaks from one run into the next.[](source:a16-promote)

A test promotes a loop that drops the pack after 20 jobs. With n = 2, each run is 8 jobs, so promotion stops with 2 clean runs.[](source:a16-gate-test)

## What do the cost tests measure on the recordings? {#reliability-and-evaluation-phase-4-0e8a35a1}

Every expected number in the cost tests was worked by hand from the trace lines. A passing test is the function agreeing with arithmetic anyone can redo.[](source:a14-cost-test)

| Recording | Measured |
| --- | --- |
| `audit-atlas`, call 1 | 23 input and 42 output tokens, 65 in all, 1,165 micro-dollars[](source:a14-cost-test) |
| `audit-atlas`, call 2 | 110 input and 42 output tokens, 152 in all, 1,600 micro-dollars |
| `audit-atlas`, totals | 2 calls, 217 tokens, 2,765 micro-dollars, 2,671 ms from start to end |
| `tight-budget`, call 2 | Cut off after 777 ms, with 126 tokens booked as the remainder at 25 micro-dollars each |
| `tight-budget`, alert | Threshold 152, placed at call 2 with 191 tokens, marked estimated |
| `tight-deadline-resume` | Carries 2 calls and 183 tokens, adds call 3, ends at 3 calls and 335 tokens |
| `audit-atlas-grounded` | The pack is `MOD-004` and `MOD-006`, 509 characters, estimated at 128 tokens per call |

The paired run without the pack measures 129 input tokens less on each call. The estimate of 128 lands within two tokens of it.[](source:a14-cost-test)

| Change to a recording | Result |
| --- | --- |
| One more output token on call 2 | Totals 218 against a record of 217, and `agrees` is false[](source:a14-cost-test) |
| `tokensSpent` lowered to 60 on `tight-budget` | The remainder falls below zero, `agrees` is false, and no span has negative dollars |
| No `job_ended` | `recorded` is null, and `agrees` is false |
| Two holds on one tool | Each held gate gets its own wait, 100 ms and 1,000 ms |

On every recording, the report places an alert exactly when `job_ended` noted one.[](source:a14-cost-test)

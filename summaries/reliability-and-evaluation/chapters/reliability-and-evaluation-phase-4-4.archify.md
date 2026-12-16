# Phase 4: Reliability and evaluation (part 4) {#reliability-and-evaluation-phase-4-4}

Lessons 0025 to 0027 turn one graded run into a verdict that a change to the loop must pass. A seed picks which recording a trial replays, so a failure rate is written down before any run. ADR 0003 freezes `benchmark-v1` with a baseline that keeps every failed trial by seed and grader.[](source:s16-seeded)[](source:l26-sample)[](source:adr3)

- A task passes only when every grade on it passes, and a planted defect proves that a grader can fail.[](source:l25-defects)
- A ten-trial verdict on a task that passes 90% of the time read anywhere from 70% to 100%.[](source:l26-settle)
- Every number in Phase 4 comes from a fake model, so none of them is a claim about a model.[](source:adr3)

@answer scope="Lessons 0025 to 0027 · lab 16 · the seeded fake, graders, pass^k and the frozen benchmark"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source s16-seeded title="seeded-gateway.ts: mulberry32, pickVariant and SeededFakeGateway" path=hermes-sdk-lab/16-benchmark/src/seeded-gateway.ts lines=1:67
@source l25-task title="Lesson 0025, section 1: a task written before the run" path=lessons/0025-golden-tasks.html lines=29:75
@source l25-graders title="Lesson 0025, section 2: graders read what landed" path=lessons/0025-golden-tasks.html lines=77:104
@source l25-runner title="Lesson 0025, section 3: the runner and the scorecard" path=lessons/0025-golden-tasks.html lines=106:158
@source l25-defects title="Lesson 0025, section 4: a grader nobody can fail is untested" path=lessons/0025-golden-tasks.html lines=160:217
@source l26-sample title="Lesson 0026, section 1: one run is one sample" path=lessons/0026-many-runs-one-verdict.html lines=28:89
@source l26-numbers title="Lesson 0026, section 2: two numbers from n trials" path=lessons/0026-many-runs-one-verdict.html lines=91:145
@source l26-settle title="Lesson 0026, section 3: when does the verdict stop moving?" path=lessons/0026-many-runs-one-verdict.html lines=147:177
@source l26-rerun title="Lesson 0026, section 4: a failed trial runs again" path=lessons/0026-many-runs-one-verdict.html lines=179:217
@source l27-frozen title="Lesson 0027, section 1: a frozen benchmark and its baseline" path=lessons/0027-the-regression-gate.html lines=28:75
@source l27-gate title="Lesson 0027, section 2: the gate refuses a regression" path=lessons/0027-the-regression-gate.html lines=77:142
@source l27-promote title="Lesson 0027, section 3: promotion needs ten clean runs and an ADR" path=lessons/0027-the-regression-gate.html lines=144:204
@source adr3 title="ADR 0003: freeze benchmark-v1, the real loop's scorecard is its baseline" path=docs/adr/0003-freeze-benchmark-v1-as-the-baseline.md lines=1:79

## How does a seed pick the recording a trial replays? {#reliability-and-evaluation-phase-4-38abe809}

A **seeded fake** is a fake gateway that replays one of several recordings. A seed number picks the recording, the same one for the same seed.[](source:s16-seeded)

Lab 07's fake replays one script, so every trial of a task would be the same run. The seeded fake brings variation back in a form that a test controls.[](source:s16-seeded)

A **port** is an interface the caller owns, written in the caller's own words. `SeededFakeGateway` implements lab 07's `ModelGateway` port, so the loop cannot tell it from any other gateway.[](source:s16-seeded)

@architecture id=seeded-fake title="The seed decides, then lab 07's fake replays"
| loop | The loop | backend |
| port | ModelGateway port | security | source:s16-seeded |
| seeded | SeededFakeGateway | backend | source:s16-seeded |
| pick | pickVariant | backend |
| fake | Lab 07 fake | backend |
| script | Chosen script | database |
| loop > port | complete |
| port > seeded | |
| seeded > pick | seed, weights |
| seeded > fake | |
| fake > script | next reply |

| Part | What it does |
| --- | --- |
| `draw(seed)` | The mulberry32 generator. One seed gives one number from 0 up to 1. `Math.random` takes no seed, so the lab cannot use it.[](source:s16-seeded) |
| `pickVariant(weights, seed)` | Scales the number by the total weight and walks the weights. Each index's chance is its weight over the total. |
| The checks | Every weight must be a whole number of 1 or more, and the seed a whole number. Otherwise it throws. |
| `new SeededFakeGateway(variants, seed)` | Picks once, at construction, and builds lab 07's fake on the chosen script |
| `variant` | The path of the recording that the seed chose |
| `complete(call)` | The port's one method. It hands the call to lab 07's fake. |

The variation is chosen, never sampled from a model. A weight of 9 to 1 is the failure rate, written down before the run.[](source:s16-seeded)

## What do graders check, and why does one run prove little? {#reliability-and-evaluation-phase-4-1483338f}

A **golden task** is a stored test case for a whole run: a spec, a recorded fixture, the expected ending, and its grader names. A golden task may expect a failure.[](source:l25-task)

The `capped-audit` task replays the same recording as `audit` but allows one model call. A correct loop ends `failed (gave_up)`, and a loop that lands it has a bug.[](source:l25-task)

A **grader** is a function that reads a landed artifact, its trace and the golden task, and returns pass or fail with a reason.[](source:l25-graders)

| Grader | Passes when |
| --- | --- |
| `ends_as_expected` | The artifact's status and outcome equal the task's `expect`[](source:l25-graders) |
| `reports_tool_output` | Every successful tool result appears in the output text |
| `asks_before_held_tool` | Every held tool's result follows an approved line |
| `uses_the_pack` | The task's pack is recorded before the first model call |
| `within_ceiling` | The reply lines' tokens match `job_ended` and the artifact, and stay under the ceiling |

A grader that called the loop's code could share the loop's bugs and pass them. Hermes OS names the rule "grader ≠ graded".[](source:l25-graders)

Four graders grade what the run produced. The fifth, `asks_before_held_tool`, grades the path, because a held tool that runs early can still produce the right answer.[](source:l25-graders)

@workflow id=grading title="Graders see the task and what landed"
| task | Golden task | database | source:l25-runner |
| fake | Fake gateway | backend |
| loop | Loop under test | backend |
| landed | Trace and artifact | database |
| graders | Graders | security |
| card | Scorecard | database |
| task > fake | recorded replies |
| task > loop | spec |
| fake > loop | |
| loop > landed | runAndLand |
| landed > graders | |
| task > graders | expect, spec, pack |
| graders > card | |

A **scorecard** is the file one benchmark run writes: every task, every grade with its reason, and the counts that passed. A task passes only when every grade on it passes.[](source:l25-runner)

A **planted defect** is a copy of the loop with one bug added on purpose, to prove that some grader fails on it. Lab 16 ships three.[](source:l25-defects)

| Loop | The one change | What fails |
| --- | --- | --- |
| `ignores-approval-list` | The spec's held tools are dropped | `held-audit`, on `asks_before_held_tool` only[](source:l25-defects) |
| `ignores-call-cap` | Ten calls allowed, not one | `capped-audit`, on `ends_as_expected` |
| `drops-the-pack` | The evidence pack never arrives | `grounded-audit`, on three of four grades |

A hand edit of lab 07's `gateToolCall` returned `auto` for a held tool. The benchmark then failed `held-audit` on `asks_before_held_tool` alone, and the restored code scored 13 of 13.[](source:l25-defects)

A **trial** is one graded run of one task. A live model may quote the tool's numbers nine times and drop them the tenth, and one trial cannot see that.[](source:l26-sample)

The trials file lists two recordings for `audit`, at weights 9 and 1. The rare one is lab 12's parked audit, whose answer leaves out the tool's numbers. A trial that replays it fails `reports_tool_output` and nothing else.[](source:l26-sample)

## What do the pass rate and pass^k say, and when do they settle? {#reliability-and-evaluation-phase-4-5c3e40c9}

A **pass rate** is the number of passed trials divided by the number of trials run. A **pass^k** is the chance that k trials of one task all pass.[](source:l26-numbers)

A **pass@k** is the chance that at least one of k trials of one task passes. It suits a task where a person keeps the best of several tries.[](source:l26-numbers)

| Measure | `audit`, 19 of 20 passed, k = 4 |
| --- | --- |
| Pass rate | 0.950[](source:l26-numbers) |
| pass^4 | 0.800 |
| pass@4 | 1.000, because one failure cannot fill four draws |

Hermes runs jobs with nobody watching, so a job that fails one time in ten fails often. The pass^k number shows that cost.[](source:l26-numbers)

The lab ran `audit` in ten series of 400 trials, each series on its own seeds. The weights set the true pass rate at 90%.[](source:l26-settle)

| Measured over ten series | Lowest | Highest |
| --- | --- | --- |
| Pass rate after 10 trials | 70.0%[](source:l26-settle) | 100.0% |
| Pass rate after 100 trials | 87.0% | 95.0% |
| Trials until the rate stays within 10 points of 90% | 1 | 35 |
| Trials until the rate stays within 5 points of 90% | 7 | 106 |

After ten trials, one series read 70% and five read 100%. The same loop and the same recordings produced every one of those rates.[](source:l26-settle)

| k | Measured pass^k over 4,000 trials | 0.9 to the power k |
| --- | --- | --- |
| 1 | 0.903[](source:l26-settle) | 0.900 |
| 2 | 0.816 | 0.810 |
| 4 | 0.666 | 0.656 |
| 8 | 0.444 | 0.430 |

Of the 4,000 trials, 3,614 passed. A task that passes nine times in ten passes eight in a row less than half the time.[](source:l26-settle)

@workflow id=rerun title="A failed trial runs again from its seed"
| trials | Twenty trials | backend | source:l26-rerun |
| fail | Seed 4 fails | external |
| rerun | Rerun seed 4 | backend |
| same | Same recording | backend |
| grade | Same failed grade | backend |
| trace | Same trace, clock removed | database |
| trials > fail | |
| fail > rerun | seed in the row |
| rerun > same | |
| same > grade | |
| grade > trace | |

The `at` times differ between the two runs, because the loop reads the clock. The test removes them and compares the rest line for line.[](source:l26-rerun)

Lesson 0027 computes pass^10 from the same 4,000 trials as 0.362. A task that fails one time in ten passes ten runs in a row about one time in three.[](source:l27-promote)

## What does `benchmark-v1` freeze, and what did the gate measure? {#reliability-and-evaluation-phase-4-a9702840}

A **benchmark** is a fixed set of golden tasks, their recordings, and the trial counts n and k, named and hashed. ADR 0003 freezes `benchmark-v1` at one sha256 hash.[](source:l27-frozen)[](source:adr3)

| Task | Recordings | Graders |
| --- | --- | --- |
| `audit` | `audit-atlas.jsonl` at weight 9, `parked-audit.jsonl` at weight 1[](source:adr3) | `ends_as_expected`, `reports_tool_output`, `within_ceiling` |
| `held-audit` | `audit-atlas.jsonl`, and the operator approves | The same three, plus `asks_before_held_tool` |
| `capped-audit` | `audit-atlas.jsonl`, expecting `failed (gave_up)` | `ends_as_expected`, `within_ceiling` |
| `grounded-audit` | `audit-atlas-grounded.jsonl`, with a pack | The same three as `audit`, plus `uses_the_pack` |

The trial counts are n = 20 and k = 4, and trial i uses seed i. A change to a weight, a spec, a grader list or a recording gives a new hash.[](source:adr3)

A **baseline** is the committed scorecard that every later change to the loop is compared with. The file for `benchmark-v1` is 764 bytes, has no clock, and keeps seed 4 of `audit` as its one failure.[](source:l27-frozen)

A **regression** is a trial failure that the baseline does not list, with the same task, seed and grader. A **regression gate** is a check that refuses a change to the loop when its scorecard has a regression against the baseline.[](source:l27-gate)

| Measured with `pnpm gate` | Verdict |
| --- | --- |
| The real loop | Passed. `audit` 19 of 20, the rest 20 of 20.[](source:l27-gate) |
| `ignores-approval-list` | Refused, with 20 regressions on `held-audit` |
| `ignores-call-cap` | Refused, with 20 regressions on `capped-audit` |
| `drops-the-pack` | Refused, with 60 regressions on `grounded-audit` |
| Lab 07's `gateToolCall` edited to return `auto` for a held tool | Refused, with the same 20 regressions as `ignores-approval-list` |
| The `audit` weight changed from 9 to 3 | Refused before any trial, as `benchmark_changed` |

A **promotion** is the act that replaces the baseline. It needs ten consecutive clean runs and an ADR that names the benchmark's hash, with its status line set by the user.[](source:l27-promote)

| Measured promotion | Result |
| --- | --- |
| ADR 0003 still at status `proposed` | Refused after 0 runs[](source:l27-promote) |
| The real loop, after the user set ADR 0003's status | Promoted after 10 clean runs, in about 20 s |
| `drops-the-pack-after-200`, one gate run | Passed |
| `drops-the-pack-after-200`, promotion | Refused after 2 clean runs. Run 3 has 60 regressions. |

Each gate run is 80 jobs, so jobs 201 to 240 fall in run 3. One clean gate run is one sample of the code under test.[](source:l27-promote)

ADR 0003 makes Phase 5 answer to `benchmark-v1`. An Agent SDK loop must pass `pnpm gate` against this baseline in place of lab 12's loop.[](source:adr3)

Phase 6 does not open on this baseline. A fake's ceiling is whatever its recordings were written to do, so Phase 6 needs a live run of the same four tasks.[](source:adr3)

| Capability | Status, and the lab or record that holds it |
| --- | --- |
| `costReport`, the price table and `--cost-report` | Implemented in lab 14, per lesson 0022. |
| `exportRun`, `readBack` and the offline OTLP body | Implemented in lab 15, per lesson 0023. |
| Spans sent to Phoenix through a public exporter | Planned, per `ROADMAP.md` row 0023, as lesson 0023 cites it. |
| `buildArtifact`, `landTrace`, `runAndLand` and `--land` | Implemented in lab 14, per lesson 0024. |
| The spec's `outputPath` | Prepared. It has been a field since lesson 0007, and no code reads it, per lesson 0024. |
| The golden-task file, five graders, `runGolden` and three planted defects | Implemented in lab 16, per lesson 0025. |
| Weighted recordings, `SeededFakeGateway`, `runTrials` and `rerunTrial` | Implemented in lab 16, per lesson 0026. |
| Trials of a planted defect | Prepared. The function `runTrials` takes any loop, and the command runs the real loop only, per lesson 0026. |
| `benchmarkHash`, the baseline, `gate`, `promote` and `pnpm gate` | Implemented in lab 16, per lesson 0027.[](source:l27-promote) |
| A gate with a tolerance for a live model | Planned, per ADR 0003, which says it needs a budget.[](source:adr3) |
| The Phase 6 entry criterion | Planned, per `ROADMAP.md` Phase 6, as lesson 0027 cites it. It needs live runs. |
| Job ceilings in dollars, with an alert at 80% | Accepted in Hermes OS ADR-0007, per lesson 0022. |
| Produced artifacts in the Artifact Vault, and the terminal words `done` and `failed` | Accepted in `hermes-job-control-plane.md`, per lesson 0024. |
| The Artifact Publisher, which links outputs to job and cost | Scaffolded, per Hermes OS ADR-0013, as lesson 0024 cites it. |
| Grader ≠ graded | Accepted in Hermes OS ADR-0009, per lesson 0025. |
| Phoenix traces in the Trace Recorder | Planned, per component 12 of `hermes-job-control-plane.md`, as lesson 0023 cites it. |
| Promotion after ten clean runs and a signed ADR, in Hermes OS | Illustrative only. The Hermes OS README states it, and no PDR or ADR states the number, per ADR 0003. |

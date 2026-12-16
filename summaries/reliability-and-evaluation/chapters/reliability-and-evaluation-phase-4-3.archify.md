# Phase 4: Reliability and evaluation (part 3) {#reliability-and-evaluation-phase-4-3}

Every run lands as one folder, and a golden-task file states what a correct run ends as. Lab 16 then runs each task n times on seeds 1 to n, so any failed trial can run again from its seed.[](source:l24-folder)[](source:b16-golden)[](source:b16-trials)

- The folder is computed from the trace file, so a dead process can still land later.[](source:l24-ends)
- A task file is parsed and never trusted, and five rules relate one field to another.[](source:b16-golden)
- A trial's result depends on its seed and nothing else.[](source:b16-trials-test)

@answer scope="Lessons 0024 to 0026 · labs 14 and 16 · landing, golden tasks, pass^k and trials"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source l24-folder title="Lesson 0024, section 1: a run leaves one folder" path=lessons/0024-landing-the-outputs.html lines=30:68
@source l24-ends title="Lesson 0024, section 3: every way a run ends" path=lessons/0024-landing-the-outputs.html lines=127:171
@source l24-tear title="Lesson 0024, section 4: a kill cannot tear the folder" path=lessons/0024-landing-the-outputs.html lines=173:232
@source l25-graders title="Lesson 0025, section 2: graders read what landed" path=lessons/0025-golden-tasks.html lines=77:104
@source b16-golden title="golden-task.ts: the golden-task file and its admission" path=hermes-sdk-lab/16-benchmark/src/golden-task.ts lines=1:131
@source b16-golden-test title="golden.test.ts: admission, graders, runner and defects" path=hermes-sdk-lab/16-benchmark/tests/golden.test.ts lines=62:289
@source b16-passhatk title="trials.ts: choose and passHatK" path=hermes-sdk-lab/16-benchmark/src/trials.ts lines=68:84
@source b16-trials title="trials.ts: trials, series and the trial scorecard" path=hermes-sdk-lab/16-benchmark/src/trials.ts lines=1:197
@source b16-variants title="runner.ts: variantsFor reads each recording once" path=hermes-sdk-lab/16-benchmark/src/runner.ts lines=78:88
@source b16-trials-main title="trials-main.ts: pnpm trials" path=hermes-sdk-lab/16-benchmark/src/trials-main.ts lines=1:110
@source b16-trials-test title="trials.test.ts: seeds, pass^k, settle point and rerun" path=hermes-sdk-lab/16-benchmark/tests/trials.test.ts lines=51:230

## Why does a run land as one folder, and what can the trace not say? {#reliability-and-evaluation-phase-4-3aacb4de}

An **artifact** is the folder one run leaves under `artifacts/<run>/`: its output, its status, and links to its trace and cost report. A reader opens only one of its two files.[](source:l24-folder)

| File | What it holds | Written |
| --- | --- | --- |
| `cost-report.json` | Lesson 0022's whole `CostReport`[](source:l24-folder) | First |
| `artifact.json` | Status, outcome, output text, the totals, and links to the trace and the cost report | Last, so its presence means the folder is whole |

A run that ends `over_budget` still lands. Its artifact says `failed` and carries the partial text, 46 characters on the tight budget.[](source:l24-folder)

Every path to an artifact goes through the trace file. A process that the operating system kills runs no more code, but its trace file stays on disk. A later `pnpm job --land <trace.jsonl>` lands it, marked `failed`.[](source:l24-ends)

A **parked run** is a run stopped at a node by its handler, with no process holding it. Its trace and a dead run's trace end the same way, with a held gate and no `job_ended`.[](source:l24-ends)

The file cannot tell those two apart. Lab 14's `runAndLand` can, because lab 12 returns a typed park.[](source:l24-ends)

No trace line names the job. The folder therefore takes the trace file's name, and the tight-deadline run and its resume land as two folders.[](source:l24-ends)

An **atomic write** is a write to a temporary file, then a rename over the target, so no reader sees a half-written file. Lab 12's checkpoint sink writes the real file in place, so a kill there can leave half a JSON document.[](source:l24-tear)

@workflow id=folder-states title="The three states of a run's folder"
| empty | Empty folder | backend | source:l24-tear |
| cost | Cost report only | backend |
| killed | Killed here? | security |
| unread | Reads as not landed | external |
| landed | Landed | database |
| empty > cost | cost report renamed in |
| cost > killed | |
| killed > unread | yes |
| killed > landed | no |
| unread > landed | land again |

Node's documentation says that a rename overwrites the target. The Linux manual page for rename also promises an atomic swap. Windows documents no such promise, so there the guarantee rests on the order of the two steps.[](source:l24-tear)

| Layer | Does landing change it? |
| --- | --- |
| Files under `artifacts/` | Yes. Two files per run, each replaced by a rename.[](source:l24-tear) |
| The trace file | No. The landing step reads it and links to it, and never copies it. |
| The checkpoint | No. It says where a run is, and landing is about where the run ended. |
| The git repository | No. The `artifacts/` folder is ignored, and Hermes OS Wave 1 writes nothing back. |
| The spec's `outputPath` | No. It names one path per spec, so seven audit runs would overwrite one file. |

Lab 16's graders read this folder and the trace, and never the loop's code. Every import in `graders.ts` is a type import, and a test fails if one is not.[](source:l25-graders)

## What does a golden-task file hold, and what does admission refuse? {#reliability-and-evaluation-phase-4-64d15487}

A **golden task** is a stored test case for a whole run: a spec, a recorded fixture, the expected ending, and its grader names. The spec field nests lab 07's `TaskSpecSchema`, so every rule of a spec file runs inside a task file too.[](source:b16-golden)

A **fixture** is recorded data that a test replays in place of the live exchange that produced it. Here it is a trace file, or a list of weighted trace files.[](source:b16-golden)

| Field | Meaning |
| --- | --- |
| `id` | One path segment. It names the run's trace file and artifact folder.[](source:b16-golden) |
| `spec` | A TaskSpec, parsed with its defaults filled |
| `fixture` | One recording, or two or more recordings, each with a whole-number weight of 1 or more |
| `operator` | `approves` or `denies`, for a held tool |
| `pack` | The evidence pack as the loop receives it |
| `expect` | The status and the outcome that a correct loop reaches. It may be a failure. |
| `graders` | One or more of five names |

A **grader** is a function that reads a landed artifact, its trace and the golden task, and returns pass or fail with a reason. The five names are `ends_as_expected`, `reports_tool_output`, `asks_before_held_tool`, `uses_the_pack` and `within_ceiling`.[](source:b16-golden)

@workflow id=golden-admission title="How admitGoldenTasks answers"
| raw | Raw file, typed unknown | external | source:b16-golden |
| fields | Every field parses? | security |
| rules | Cross-field rules hold? | security |
| refused | The reason, no tasks | external |
| tasks | Admitted tasks | backend |
| raw > fields | |
| fields > refused | no |
| fields > rules | yes |
| rules > refused | no |
| rules > tasks | yes |

| Rule across two fields | Why |
| --- | --- |
| An operator exists exactly when the spec holds a tool | A held tool with no answer, or an answer with nothing held, is a broken task.[](source:b16-golden) |
| `asks_before_held_tool` needs a held tool | On a task with no held tool, that grader can never fail. |
| `uses_the_pack` needs a pack | The grader has nothing to look for. |
| The pack answers the spec's `evidenceQueries`, in order | A pack for other queries tests nothing about this spec. |
| No grader is named twice | One check would count twice. |

The file as a whole also refuses two tasks with one id. The shipped file admits four tasks, `audit`, `held-audit`, `capped-audit` and `grounded-audit`, with 13 grader names in all.[](source:b16-golden-test)

| Test on the graders | Result |
| --- | --- |
| `reports_tool_output` on the parked audit | Fails, because the answer "Audit complete." drops the tool's numbers.[](source:b16-golden-test) |
| `uses_the_pack` with the pack recorded after the first call | Fails with "the pack was recorded after a model call". |
| `within_ceiling` with an artifact that says 100 tokens | Fails. The grader recounts 217 tokens from the reply lines. |
| The real loop through `runGolden` | 13 of 13 grades. The statuses are `done`, `done`, `failed` and `done`. |
| A held task with no operator wired | Fails `reports_tool_output` only, because the default denial leaves nothing to report. |
| A loop that throws | It still lands. The scorecard names the crash, and `ends_as_expected` fails. |

## How is pass^k computed from n trials? {#reliability-and-evaluation-phase-4-845b9de9}

A **pass^k** is the chance that k trials of one task all pass. It says whether the task can be trusted k times in a row.[](source:b16-passhatk)

Lab 16 uses the estimator from the τ-bench paper, section 3. With n trials run and c passed, pass^k is C(c, k) divided by C(n, k).[](source:b16-passhatk)

That ratio is the chance that k trials, drawn from the n without replacement, all passed.[](source:b16-passhatk)

@workflow id=pass-hat-k title="How passHatK answers"
| inputs | n, c and k | external | source:b16-passhatk |
| valid | k from 1 to n, c from 0 to n? | security |
| throw | Throws | external |
| few | Fewer than k passed? | security |
| zero | Returns 0 | backend |
| ratio | Returns C(c, k) over C(n, k) | backend |
| inputs > valid | |
| valid > throw | no |
| valid > few | yes |
| few > zero | yes |
| few > ratio | no |

The helper `choose` computes C(n, k) as a product of k fractions, so no factorial overflows.[](source:b16-passhatk)

| Case | pass^k |
| --- | --- |
| k = 1 | The pass rate, c divided by n[](source:b16-passhatk) |
| n = k | 1 when every trial passed, 0 otherwise |
| n = 10, c = 9, k = 2 | C(9, 2) over C(10, 2), which is 36 over 45, or 0.8 |
| c below k | 0 |

## How does `runTrials` run n trials and keep each one repeatable? {#reliability-and-evaluation-phase-4-1525d19e}

A **trial** is one graded run of one task. One trial is one sample, so a loop that passes once may fail the next time the model answers differently.[](source:b16-trials)

The function `variantsFor` reads each recording of a task once and turns it into a script for the fake model. A seed then picks one script per trial.[](source:b16-variants)

@workflow id=trial-run title="One task, n trials"
| read | Read recordings once | database | source:b16-variants |
| seed | Seed i, from 1 to n | backend | source:b16-trials |
| pick | Seed picks a recording | backend |
| once | Run, land and grade | backend |
| row | Trial row with seed | database |
| card | trials.json | database |
| read > seed | |
| seed > pick | |
| pick > once | |
| once > row | |
| row > card | after n trials |

Each trial gets the run name `<task>-s<i>`, so its trace and artifact do not overwrite another trial's. A row records the seed, the recording, the pass, and the graders that failed.[](source:b16-trials)

A **pass rate** is the number of passed trials divided by the number of trials run. The trial scorecard holds it beside pass^k for each task, and it holds no clock.[](source:b16-trials)

| Command | What it does |
| --- | --- |
| `pnpm trials` | Every task in `tasks/trials.json`, with n = 20 and k = 4[](source:b16-trials-main) |
| `pnpm trials --n 40 --k 8` | Other counts. A k larger than n is a usage error. |
| `pnpm trials --rerun audit --seed 7` | One trial again, from its seed |
| `pnpm trials --settle` | Ten series of 400 trials of `audit`, each on its own seeds |

The settle measurement reports when the running pass rate stays within 5 and within 10 points of the rate that the weights imply.[](source:b16-trials-main)

| Test | Result |
| --- | --- |
| A seed picks a recording | The same seed picks the same one. Over 1,000 seeds at weights 9 and 1, the rare one is picked 71 to 129 times.[](source:b16-trials-test) |
| The trials file | `audit` replays `audit-atlas.jsonl` at weight 9 and `parked-audit.jsonl` at weight 1. |
| Twenty `audit` trials | Seeds 1 to 20. A trial on `parked-audit.jsonl` fails `reports_tool_output` and nothing else. |
| A task with one recording | The same result on every trial: 8 of 8 passed, pass^8 = 1. |
| A second run with the same counts | The same bytes in `trials.json` |
| pass^k values | (n 4, c 4, k 4) is 1, (4, 3, 4) is 0, and (10, 9, 8) is 9 over 45. |
| A failed trial, run again from its seed | The same recording, the same failed grade, and the same trace once the clock is removed |

---
type: lesson-map
title: The First Live Benchmark
lesson: "0029"
phase: 5
date: 2026-12-16
material: lessons/0029-the-first-live-benchmark.html
lab: hermes-sdk-lab/17-local-gateway
tags:
  - lesson-map
---

# Lesson 0029 — The First Live Benchmark

A [[series]] is one full run of a [[benchmark]] on a live model: every task, 20 trials each, written to a new folder. Each series also reports [[protocol-validity|protocol validity]], the share of model calls that returned a parsed reply. A [[confidence-interval|confidence interval]] is a range, computed from n trials, that likely holds a task's true [[pass-rate|pass rate]]. ADR 0005's live gate compares rates with intervals and refuses new failing [[grader|graders]].

Material: [open the lesson](../../lessons/0029-the-first-live-benchmark.html) · lab: `hermes-sdk-lab/17-local-gateway/`, `tests/live-evidence.test.ts`, `evidence/2026-12-16/` · baseline: `hermes-sdk-lab/16-benchmark/baselines/benchmark-v1.live-qwen38.json`.

## One series

```mermaid
sequenceDiagram
    participant R as runLiveTrials
    participant G as RecordingGateway
    participant A as OpenAICompatGateway
    participant S as llama-server
    R->>S: preflight, GET /props and /slots
    R->>R: hash check, new folder
    loop 20 trials per task
        R->>G: complete(call)
        G->>A: complete(call)
        A->>S: POST /v1/chat/completions
        S-->>A: streamed frames
        A-->>G: GatewayResult
        G->>G: keep request, result, GPU seconds
        G-->>R: GatewayResult
        R->>R: graders score the trial
    end
    R->>R: write series.json, measurements.json
```

| Task | Passed, each of 3 series | Failing grader | GPU seconds, series 1 |
|---|---|---|---|
| `audit` | 0 of 20 | `reports_tool_output` | 97.3 |
| `held-audit` | 0 of 20 | `reports_tool_output` | 97.4 |
| `capped-audit` | 20 of 20 | none | 36.8 |
| `grounded-audit` | 0 of 20 | `reports_tool_output` | 251.2 |

The live reply states the tool's three numbers correctly in its own words. `reports_tool_output` wants the tool's output string word for word, so it fails. The fake model passed because it copied the string.

## The live gate and promotion

```mermaid
flowchart LR
    S1["series 1"] -->|"wilson, failing graders"| B["intervals and known failures"]
    B --> G{"live gate"}
    S2["series 2"] --> G
    S3["series 3"] --> G
    G -->|"rate outside, or new failure over 0.05"| X["REFUSED"]
    G -->|"both pass"| A{"ADR 0005 accepted, both hashes named?"}
    A -->|"yes"| P[("benchmark-v1.live-qwen38.json")]
    A -->|"no"| W["no baseline written"]
```

The owner chose a new-failure frequency of 0.05: one new failing run in 20 passes, and two refuse. Series 2 and 3 passed. The owner accepted ADR 0005 on 2026-12-16, and `pnpm live-gate --promote` wrote the live baseline. The fake baseline did not change.

## Where it sits in Hermes OS

Scenario step S9 (scoring against golden tasks) gets live numbers. S4 (model calls) is measured by protocol validity: 140 of 140 in each series.

## Limits

- GPU seconds are sampled from the whole device, so the desktop counts too.
- Recordings and wire files stay outside the repo. The commit holds scores and measurements.
- All three series ran in one session on one build. Temperature 0 and seed 42 gave one reply text per task in all 60 trials; ADR 0005 does not rely on that.

## Terms introduced

[[series]] · [[protocol-validity]] · [[confidence-interval]]

```dataview
TABLE term AS Term, category AS Category, status AS Status
FROM "wiki/terms"
WHERE type = "glossary-term" AND lesson = "0029"
SORT category ASC, term ASC
```

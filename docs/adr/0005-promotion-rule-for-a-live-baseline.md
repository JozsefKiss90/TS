# ADR 0005 — Promotion rule for a live baseline

- **Status:** accepted, 2026-12-16 (proposed 2026-12-10)
- **Scope:** `benchmark-v1` on a pinned local profile; not the fake baseline.

## Context

ADR 0003's byte-identical seeded trials measure the harness. Even temperature
zero does not make live GPU inference bit-exact across runtime builds.
Recorded replies, not seeds, are the source of deterministic replay.

## Decision

- Keep benchmark and profile hashes unchanged across three consecutive series.
- Each series has n = 20 per task, k = 4.
- Each task's pass rate stays within the first series' 95% Wilson interval.
- A new (task, grader) failure may not exceed an explicitly selected frequency.
  **Owner decision, 2026-12-16:** 0.05. The check is `count / 20 > 0.05`, so
  one new failing run in 20 passes and two refuse.
- Tool-protocol validity is at least 95% in each series. Count every attempted
  model call, including failed requests, in the denominator. This conservative
  definition avoids hiding transport failures by dropping them.
- An accepted promotion ADR must name both benchmark and profile hashes.

The implementation is `hermes-sdk-lab/16-benchmark/src/live-baseline.ts`.
Its `gate` compares rates and failure modes, never seeds. Its `promoteLive`
evaluates supplied series and does not write a baseline or accept this ADR.
Consecutive execution and independent evidence must be verified by the owner;
three supplied copies of a series do not establish three live measurements.

Baseline: `hermes-sdk-lab/16-benchmark/baselines/benchmark-v1.live-qwen38.json`,
promoted 2026-12-16 from the three series below.
The frozen fake baseline remains untouched.

## Evidence required before acceptance

Restore the original frozen recordings missing from this checkout. Complete
and verify the runtime profile, capture the wire fixtures, verify abort frees
the server slot, instrument GPU time, and record three actual series.
Record the selected failure frequency and benchmark/profile hashes here.
Low pass rates are findings, not permission to change frozen tasks.

## Acceptance, 2026-12-16

Accepted by the owner after three consecutive series, run 21:50 to 22:15 on
one idle GPU, each into a new folder (lesson 0029).

- Benchmark hash: `sha256:22a1ae48ac33a776a205f705783587144f0284a5eccbb3c6c4b4046020f218a6`
- Profile hash: `sha256:e3ce54c69e3941282e714d4855551b5e4ee44ef411d25190eb6053bf6c76bd5c`
  (`profiles/local-qwen38.json`: Qwen3.8-27B UD-Q4_K_M, `llama-server` b13070-b40e0def7)
- New-failure frequency: 0.05.
- Evidence: `hermes-sdk-lab/17-local-gateway/evidence/2026-12-16/series-{1,2,3}.json`
  and `measurements-{1,2,3}.json`. Recordings and wire files are kept outside
  the repo.

All three series scored the same: `capped-audit` 20 of 20; `audit`,
`held-audit` and `grounded-audit` 0 of 20, each failing only
`reports_tool_output`. Protocol validity was 140 of 140 calls in each series.
The model reports the tool's three numbers correctly but not as the exact
string the grader requires. This is a finding about the grader, recorded as
the baseline's known failure. The frozen tasks are not changed; a grader that
reads the numbers would be a new benchmark with a new hash.

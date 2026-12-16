# ADR 0005 — Promotion rule for a live baseline

- **Status:** proposed, 2026-12-10
- **Scope:** `benchmark-v1` on a pinned local profile; not the fake baseline.

## Context

ADR 0003's byte-identical seeded trials measure the harness. Even temperature
zero does not make live GPU inference bit-exact across runtime builds.
Recorded replies, not seeds, are the source of deterministic replay.

## Proposed decision

- Keep benchmark and profile hashes unchanged across three consecutive series.
- Each series has n = 20 per task, k = 4.
- Each task's pass rate stays within the first series' 95% Wilson interval.
- A new (task, grader) failure may not exceed an explicitly selected frequency.
  **Open owner decision:** the frequency; no default is accepted.
- Tool-protocol validity is at least 95% in each series. Count every attempted
  model call, including failed requests, in the denominator. This conservative
  definition avoids hiding transport failures by dropping them.
- An accepted promotion ADR must name both benchmark and profile hashes.

The implementation is `hermes-sdk-lab/16-benchmark/src/live-baseline.ts`.
Its `gate` compares rates and failure modes, never seeds. Its `promoteLive`
evaluates supplied series and does not write a baseline or accept this ADR.
Consecutive execution and independent evidence must be verified by the owner;
three supplied copies of a series do not establish three live measurements.

Intended baseline: `hermes-sdk-lab/16-benchmark/baselines/benchmark-v1.live-qwen38.json`.
It does not exist until accepted promotion with real measurements.
The frozen fake baseline remains untouched.

## Evidence required before acceptance

Restore the original frozen recordings missing from this checkout. Complete
and verify the runtime profile, capture the wire fixtures, verify abort frees
the server slot, instrument GPU time, and record three actual series.
Record the selected failure frequency and benchmark/profile hashes here.
Low pass rates are findings, not permission to change frozen tasks.

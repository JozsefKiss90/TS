# ADR 0004 — Live runs on a pinned local model

- **Status:** accepted, 2026-12-10 (owner instruction to implement `PLAN.md`)
- **Scope:** this course workspace, not Hermes OS.
- **Amends:** the 2026-10-30 fake-only run-source decision from Phase 5 onward.
  Phase 4 and ADR 0003's fake baseline remain unchanged.

## Decision

Allow live runs against workstation `llama-server` only. Require a pinned model
profile. Tests remain offline by default. There is no cloud fallback, including
on transport, authorization, protocol or context-overflow errors.

Phase 5 evaluates `@qwen-code/sdk`, after the hand-written local gateway and
live benchmark. The Claude Agent SDK is an optional later comparison.
Qwen-Agent is a Python reference for tool-call debugging, not a dependency.
No SDK version or interface is claimed verified by this ADR; pin and verify
them against current primary documentation and installed declarations before
lesson 0030.

Every live measurement records model identity, GGUF hash, quantization,
runtime build, chat-template hash, context limit, sampling settings and seed.
A change to any profile field needs a separate live baseline.
Never compare a live series to the fake's seed-paired baseline.

## Baseline profile appendix

External source inspected 2026-12-10: `~/AI/profiles/local-qwen38.env`.

| Field | Pin / recorded evidence |
|---|---|
| Profile | `local-qwen38` |
| Model | Qwen3.8-27B, unsloth UD-Q4_K_M |
| GGUF SHA256 | `1bce504dfecd84153666928a41d8a66706f0158d3a317bc5196b72819d7dc529` |
| Source revision | `unsloth/Qwen3.8-27B-GGUF@4af51b3542f775b0a8e4b310bfb3f17e01c306c9` |
| Runtime | llama.cpp Vulkan `b13070-b40e0def7` (`/props`, 2026-12-10) |
| Chat-template SHA256 | `12827f24b742ea4e80cdc12dbcf9622227056b9f797252a3149263d4f9aaadce` (`/props`) |
| Context / endpoint | 131072 tokens / `http://127.0.0.1:8081/v1` |
| Reported peak whole-card VRAM | 24.3 GiB during a 117.7K-token request |
| Reported checks | 117.7K needle; >128K HTTP 400; five multi-turn tool rounds |

The model qualification figures are external records, not measurements repeated
in TS. Read-only `/props` inspection confirmed the model filename, full build,
template hash, context size and one slot on 2026-12-10. That slot was busy;
no inference request was submitted.

The complete benchmark profile is
`hermes-sdk-lab/17-local-gateway/profiles/local-qwen38.json`.
Its chosen request settings are temperature 0, top-p 1, top-k 0, min-p 0 and
seed 42; they override server defaults on every request. No server settings
were changed. The CLI preflight refuses a different build, template, context,
model filename, slot count or busy slot. The server does not attest the GGUF
checksum, so deploying the qualified file remains an operator responsibility.

`local-coder` (Qwen3-Coder-30B-A3B-Instruct Q4_K_M) is a speed comparison
only. Before a failure counts as the single-agent ceiling, rerun the same task
on a larger profile: the 70B offload lane or an explicitly approved Claude
spot run. That approval is a separate action, never an automatic fallback.
If the larger model passes, the Phase 6 gate remains shut.

## Consequences

- One GPU, concurrency one: coordination costs wall time and GPU time.
- Two roles on the same weights are not independent graders.
- Local token pricing is $0 of API spend, not free electricity or hardware.
  GPU active time is unknown without instrumentation; never label wall time
  as measured GPU-seconds. Opt-in sysfs instrumentation integrates sampled
  device-wide busy percentage. It is an estimate, includes desktop/other
  users, and is labeled `sampled_device_busy`, not a per-process hardware timer.
- ADR 0005 remains proposed until real series support owner-selected thresholds.
- ADR 0006 must be written from the SDK comparison, not in advance.

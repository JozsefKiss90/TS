---
type: lesson-map
title: The Agent SDK, Evaluated
lesson: "0030"
phase: 5
date: 2026-12-17
material: lessons/0030-the-agent-sdk-evaluated.html
lab: hermes-sdk-lab/18-agent-sdk
tags:
  - lesson-map
---

# Lesson 0030 — The Agent SDK, Evaluated

An [[agent-sdk|agent SDK]] is a library that runs the whole tool loop: it calls the model, runs the tools, and reports each step. The package `@qwen-code/sdk` 0.1.56 starts the Qwen Code CLI 0.30.5 as a child process, and the CLI calls the model over HTTP itself. Lab 18's `sdkLoop` puts it behind lab 16's `NamedLoop`, so the runner, the landing and the [[grader|graders]] do not change.

Material: [open the lesson](../../lessons/0030-the-agent-sdk-evaluated.html) · lab: `hermes-sdk-lab/18-agent-sdk/` · evidence: `18-agent-sdk/evidence/2026-12-17/`.

## One job through the SDK

```mermaid
sequenceDiagram
    participant R as runOnce
    participant L as sdkLoop
    participant C as Qwen Code CLI
    participant P as recording proxy
    participant S as llama-server
    R->>L: run(spec, gateway, options)
    L->>C: query(): settings, prompt, MCP server
    C->>P: POST /v1/chat/completions
    P->>S: the same bytes
    S-->>P: streamed frames
    P->>P: keep call, lab 17 parse, GPU time
    P-->>C: the same frames
    C->>L: assistant message
    C->>L: canUseTool, if held
    L->>L: gateToolCall, approver
    C->>L: MCP tools/call graph_health
    L-->>C: lab 07 runTool output
    C->>L: result message
    L->>R: trace lines, then JobResult
```

A [[recording-proxy|recording proxy]] forwards every request unchanged and keeps a copy. It counts calls on the wire, because the [[trace]] sees only what the SDK reports.

## What the CLI does unless told otherwise

| CLI default, measured | The fix | Result |
|---|---|---|
| 15,047-character [[system-prompt\|system prompt]] | `systemPrompt`, one line | first request 2,479 bytes, offline |
| 31 built-in tools registered | `excludeTools`, all 31 | one tool offered |
| hidden memory call after the result | `memory` off | two calls, both in the trace |
| no sampling fields sent | `samplingParams` | temperature 0 and seed 42 on every request |
| MCP tools run without asking | `permissions.ask` | a held tool reaches `canUseTool` |
| usage statistics sent out | `privacy` off | only `127.0.0.1` in an `strace` of the offline run |

## Who does each job

| Job | Lab 12's loop | Through the SDK |
|---|---|---|
| the loop, model calls | the interpreter, the port | the CLI |
| tools, approval | lab 07 | lab 07, through MCP and `canUseTool` |
| park a held call | a checkpoint | not possible: the job ends `retry_later` |
| ceiling, deadline | before each call | lab 18 aborts after a call reports usage |
| the trace | as the loop runs | written from the messages, with no call start time |

## The live series

| Task | Lab 12 passed | SDK passed | Tokens per trial, lab 12 → SDK |
|---|---|---|---|
| `audit` | 0 of 20 | 0 of 20 | 915 → 1,918 to 1,936 |
| `held-audit` | 0 of 20 | 0 of 20 | 915 → 1,924 to 1,937 |
| `capped-audit` | 20 of 20 | 20 of 20 | 409 → 895 to 902 |
| `grounded-audit` | 0 of 20 | 0 of 20 | 1,242 → 2,099 to 2,201 |

Lab 16's live gate refuses the series, on two new failing graders for `grounded-audit`: `ends_as_expected` and `within_ceiling`. The CLI's added text raised the first grounded call from 390 to 871 input tokens. [[protocol-validity|Protocol validity]] was 140 of 140, and wire and trace agreed in every trial.

## Where it sits in Hermes OS

S5 (the loop iterates) moves into the CLI. S6 (budget enforcement) and S7 (the trace) stay Hermes code, but they act after each call instead of before it. Lesson 0031 decides adopt, wrap or keep for each job, in ADR 0006.

## Limits

- One series: evidence for a comparison, not a [[baseline]].
- The default-option requests were measured against a scripted server, not the live model.
- The proxy buffers each reply, so the CLI sees no streaming.
- GPU seconds are sampled from the whole device.

## Terms introduced

[[agent-sdk]] · [[system-prompt]] · [[recording-proxy]]

```dataview
TABLE term AS Term, category AS Category, status AS Status
FROM "wiki/terms"
WHERE type = "glossary-term" AND lesson = "0030"
SORT category ASC, term ASC
```

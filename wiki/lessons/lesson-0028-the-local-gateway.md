---
type: lesson-map
title: The Local Gateway
lesson: "0028"
phase: 5
date: 2026-12-16
material: lessons/0028-the-local-gateway.html
lab: hermes-sdk-lab/17-local-gateway
tags:
  - lesson-map
---

# Lesson 0028 — The Local Gateway

An [[openai-compatible-api|OpenAI-compatible API]] is a server that accepts OpenAI's chat request shape at `POST /v1/chat/completions`. Lab 17's `OpenAICompatGateway` serves the unchanged lab 07 [[port]] from that wire. A [[model-profile|model profile]] pins what a live number came from. A [[slot]] is one place in `llama-server` where one request runs. A [[replay]] answers a model call from a recording, and refuses any call that differs from the recorded one.

Material: [open the lesson](../../lessons/0028-the-local-gateway.html) · lab: `hermes-sdk-lab/17-local-gateway/`, `pnpm test`, `pnpm capture --local-only` · fixtures: `fixtures/wire/`, `fixtures/replay/`.

## The loop sees only the port

```mermaid
sequenceDiagram
    participant L as Loop
    participant A as OpenAICompatGateway
    participant S as llama-server
    L->>A: complete(call, options)
    A->>S: POST /v1/chat/completions, stream true
    S-->>A: reasoning frames
    A-->>L: onProgress, text chars
    S-->>A: tool_calls pieces by index
    S-->>A: finish_reason, then usage
    S-->>A: [DONE]
    A->>A: Zod parse, join, JSON.parse
    A-->>L: GatewayResult, stop wants_tool
```

| Layer | Lab 07, Anthropic | Lab 17, `llama-server` | Changed? |
|---|---|---|---|
| endpoint | `POST /v1/messages`, remote | `POST /v1/chat/completions`, loopback | yes |
| auth | `x-api-key` | `authorization: Bearer …` | yes |
| tool arguments | a JSON object | a JSON string, sent in pieces | yes |
| input tokens | in the first event | in the last frame | yes, and S6 sees it |
| cancellation | abort the request | abort the request | no |
| the port | `ModelGateway` | `ModelGateway` | no |

## Record live, replay offline

```mermaid
flowchart LR
    S["llama-server"] -->|"bytes"| W["recordingFetch"]
    W --> A["OpenAICompatGateway"]
    A --> R["RecordingGateway"]
    R --> L["loop"]
    W -.->|"writes"| WF[("fixtures/wire")]
    R -.->|"writes"| RF[("fixtures/replay")]
    WF -->|"test: same bytes"| A2["OpenAICompatGateway"]
    RF -->|"expected result"| T{"equal?"}
    A2 --> T
    RF --> P["ReplayGateway"]
```

| Fixture, captured 2026-12-16 | Live result | Replayed offline |
|---|---|---|
| `plain` | "ready", 59 in, 27 out, 912 ms | equal |
| `tool-ask` | `wants_tool`, one `graph_health` call, 354 in, 70 out | equal |
| `tool-answer` | "The atlas graph currently has 3 orphan nodes.", 417 in | equal |
| `cancelled` | `aborted`, empty partial text, slot idle 106 ms later | equal |
| `unauthorized` | `rejected`, 401 | equal |

## Where it sits in Hermes OS

Scenario step S4 (model calls) gains a local adapter. S6 (budget enforcement) sees input tokens only when a call ends. S7 (the run's trace) gains `model_profile` and `model_timing` lines, which lab 12's walker skips.

## Limits

- The slot timing is one sample. The llama.cpp source states the same rule: a closed connection cancels the running task.
- The capture replaced the absolute weights path in each frame's `model` field with the file name.
- No GPU time was measured. No live run of `benchmark-v1` exists, because the frozen recordings are missing from this checkout.

## Terms introduced

[[openai-compatible-api]] · [[model-profile]] · [[slot]] · [[replay]]

```dataview
TABLE term AS Term, category AS Category, status AS Status
FROM "wiki/terms"
WHERE type = "glossary-term" AND lesson = "0028"
SORT category ASC, term ASC
```

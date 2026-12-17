---
type: lesson-map
title: Adopt, Wrap, or Keep
lesson: "0031"
phase: 5
date: 2026-12-17
material: lessons/0031-adopt-wrap-or-keep.html
lab: hermes-sdk-lab/18-agent-sdk
tags:
  - lesson-map
---

# Lesson 0031 — Adopt, Wrap, or Keep

An [[agent-sdk|agent SDK]] can take seven jobs from Hermes: the loop, tools, permissions, budgets, deadline, trace and evidence. For each job, Hermes adopts the SDK, wraps it behind a Hermes port, or keeps its own code. Its decision record, [[architecture-decision-record|ADR]] 0006, keeps all seven. Each decision rests on a test in lab 18.

Material: [open the lesson](../../lessons/0031-adopt-wrap-or-keep.html) · lab: `hermes-sdk-lab/18-agent-sdk/` · ADR: `docs/adr/0006-keep-the-loop-measure-the-sdk.md`.

## Three answers for each job

| Answer | Who does the job | What Hermes still owns |
|---|---|---|
| adopt | the SDK, with its own settings and its own record | nothing for that job. Hermes reads the result |
| wrap | the SDK, behind a Hermes port | the bounds, the record, and the check that the job ran right |
| keep | Hermes's own code, lab 12's loop | everything. The SDK does not run that job |

ADR 0001 (lesson 0021) chose skip for LangGraph.js. Keep and skip mean the same thing.

```mermaid
flowchart TD
    J["one job the SDK could take"] --> A{"SDK alone: passes the live gate,<br/>and the job still works?"}
    A -- yes --> AD["adopt"]
    A -- no --> W{"SDK behind a Hermes port:<br/>passes, and the job still works?"}
    W -- yes --> WR["wrap"]
    W -- no --> K["keep: Hermes's own code"]
```

## Probe 1: a held job cannot park

A [[session-file|session file]] is the CLI's own record of one conversation, one JSON line per step, in its home folder.

| Try | Measured | Why it is not a park |
|---|---|---|
| stop the held job | 1 reply line in the trace, 2 calls at the server | the CLI spends a call that Hermes never counts |
| read the session file | the call is `cancelled`, and the model's next reply follows it | a second record of the job, and it disagrees with Hermes's |
| `resume` with approval | the tool ran 0 times. `canUseTool` was asked 0 times | the CLI does not replay the held call |
| `continueLastTurn()` | `{ accepted: false, interruption: "none" }` | the CLI had already closed the turn |

A [[parked-run|parked run]] in lab 12 has one record and runs the held call once on approval. The SDK gives neither.

## Probe 2: a deadline does not reach the model server

```mermaid
sequenceDiagram
    participant L as sdkLoop
    participant C as Qwen Code CLI
    participant S as model server
    L->>C: query()
    C->>S: POST /v1/chat/completions
    S-->>C: token, token, token
    Note over L: deadline, 4,000 ms
    L->>L: abort(), job ends out_of_time
    S-->>C: token, token, token
    Note over C,S: CLI still running, request still open
    L->>C: stopProcesses(folder)
    C--xS: connection closed
```

An [[orphan-process|orphan process]] is a process whose parent has exited. The operating system gives it a new parent, and it keeps running. The CLI became one, and the request stayed open for the 60 s watched. Lesson 0028's own abort freed the slot in 106 ms.

## The decision

| Job | The measurement | Decision |
|---|---|---|
| loop and model calls | same pass counts, 138,826 tokens against 69,620. Live gate refused | keep |
| tools | lab 07's catalogue ran unchanged over MCP | keep |
| permissions | a held call cannot park (probe 1) | keep |
| budgets | no ceiling in the SDK. Every `grounded-audit` trial over 2,000 | keep |
| deadline | the abort ends the job, not the CLI (probe 2) | keep |
| trace | no call start time. Probe 1's second call missed | keep |
| evidence | the pack check runs in Hermes on both routes | keep |

`adr-0006.test.ts`: lab 12's three live series pass lab 16's live gate, and the SDK series fails it. `NamedLoop` stays the plug-in point, and lab 18 stays as the test bench.

## Where it sits in Hermes OS

S5 (the loop iterates), S6 (budget enforcement) and S7 (the trace) stay Hermes code. S9 (scoring against golden tasks) judged the route. Phase 5 is complete. Phase 6 stays gated on benchmark evidence.

## Limits

- Both probes ran the real CLI against a scripted server, not the live model.
- The 60 s watch ran once by hand. The test watches 5 s.
- The orphan's GPU cost on `llama-server` is inferred, not measured.
- `processesIn` reads `/proc`, so it runs on Linux only.

## Terms introduced

[[session-file]] · [[orphan-process]]

```dataview
TABLE term AS Term, category AS Category, status AS Status
FROM "wiki/terms"
WHERE type = "glossary-term" AND lesson = "0031"
SORT category ASC, term ASC
```

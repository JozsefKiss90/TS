---
term: agent SDK
aliases:
  - Agent SDK
  - Qwen Code SDK
type: glossary-term
lesson: "0030"
phase: 5
category: sdk-layer
status: introduced
introduced: 2026-12-17
tags:
  - glossary
  - sdk-layer
---

# agent SDK

A library that runs the whole tool loop for you: it calls the model, runs the tools, and returns each step as a message.

A client [[sdk|SDK]] makes one model call per method call. An agent SDK makes many, and decides when to stop. `@qwen-code/sdk` 0.1.56 does this by starting the Qwen Code CLI as a child process. The CLI calls the model over HTTP itself, so the [[model-gateway]] port never sees those calls.

**In [[lesson-0030-the-agent-sdk-evaluated|lesson 0030]]:** lab 18 puts `query()` behind lab 16's `NamedLoop`. Hermes keeps the tools, the approval decision, the ceiling, the deadline and the [[trace]]. The SDK takes the loop and the model calls.

**Why it matters for Hermes:** S5 (the loop iterates). Each job the SDK takes over is a job Hermes must measure from outside, or give up.

**Related:** [[sdk]] · [[tool-loop]] · [[mcp]] · [[recording-proxy]] · [[system-prompt]]

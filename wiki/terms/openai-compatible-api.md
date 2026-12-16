---
term: OpenAI-compatible API
aliases:
  - OpenAI-compatible server
  - chat completions API
type: glossary-term
lesson: "0028"
phase: 5
category: protocol
status: introduced
introduced: 2026-12-16
tags:
  - glossary
  - protocol
---

# OpenAI-compatible API

A server that accepts OpenAI's chat request shape at `POST /v1/chat/completions`.

The llama.cpp server, `llama-server`, offers one. It streams [[server-sent-events]] frames. Each frame is a `chat.completion.chunk` with a `delta`. Tool arguments arrive as a JSON string, in pieces joined by `index`. The last frame before `data: [DONE]` has an empty `choices` list and the `usage`.

**In [[lesson-0028-the-local-gateway|lesson 0028]]:** `OpenAICompatGateway` in lab 17 implements the unchanged lab 07 port against this shape. The endpoint, the auth header, the tool shapes and the place of the input tokens change. The media type, the abort and the port do not change.

**Why it matters for Hermes:** S4 (model calls). A second [[adapter]] serves the same [[port]], so the loop runs on a local model with no change above the port.

**Related:** [[adapter]] · [[port]] · [[model-gateway]] · [[server-sent-events]] · [[model-profile]]

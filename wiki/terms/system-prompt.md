---
term: system prompt
aliases:
  - systemPrompt
type: glossary-term
lesson: "0030"
phase: 5
category: protocol
status: introduced
introduced: 2026-12-17
tags:
  - glossary
  - protocol
---

# system prompt

Instructions sent before the operator's words on every model call, as the first message of the request.

Lab 07's loop sends none. The Qwen Code CLI sends its own coding-agent prompt by default: 15,047 characters, measured on CLI 0.30.5. The SDK option `systemPrompt` replaces it with a string. The CLI still appends one block of its own, an output-language rule.

**In [[lesson-0030-the-agent-sdk-evaluated|lesson 0030]]:** the default prompt and the 10 built-in tools made the first request 36,815 bytes. Lab 18's one-line prompt and one tool made it 2,479 bytes.

**Why it matters for Hermes:** S6 (budget enforcement). A system prompt is paid for in input tokens on every call, so it counts against the job's ceiling.

**Related:** [[agent-sdk]] · [[messages-api]] · [[cost-report]]

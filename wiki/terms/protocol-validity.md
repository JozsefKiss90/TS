---
term: protocol validity
aliases:
  - tool-protocol validity
type: glossary-term
lesson: "0029"
phase: 5
category: hermes
status: introduced
introduced: 2026-12-16
tags:
  - glossary
  - hermes
---

# protocol validity

The share of model calls in a [[series]] that returned a parsed reply. A failed request counts as invalid.

Lab 17's runner counts every call that `RecordingGateway` saw. A call is valid when the [[model-gateway|gateway]] result has `ok: true`, so the adapter's Zod parse and its tool-argument parse both passed. ADR 0005 asks for at least 0.95 in every series.

**In [[lesson-0029-the-first-live-benchmark|lesson 0029]]:** every series of Qwen3.8-27B had protocol validity 1.0.

**Why it matters for Hermes:** S4 (model calls). A model that sends broken tool calls fails here, before any [[grader]] reads its answer.

**Related:** [[series]] · [[model-gateway]] · [[grader]]

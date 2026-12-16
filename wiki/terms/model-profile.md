---
term: model profile
aliases:
  - ModelProfile
  - pinned profile
type: glossary-term
lesson: "0028"
phase: 5
category: hermes
status: introduced
introduced: 2026-12-16
tags:
  - glossary
  - hermes
---

# model profile

The pinned record of which model, server build, template, context size and sampling settings produced a live number.

Lab 17's profile is `profiles/local-qwen38.json`: Qwen3.8-27B, quant `UD-Q4_K_M`, build `b13070-b40e0def7`, 131,072 tokens of context, temperature 0 and seed 42. The profile pins the weights file and the chat template by sha256. `ModelProfileSchema` in lab 07 parses it strictly, and `profileHash` hashes the parsed value.

**In [[lesson-0028-the-local-gateway|lesson 0028]]:** the adapter sends the sampling settings and the seed on every request, because the server's own default temperature is 1.0. A live run writes the profile to the trace as a `model_profile` line.

**Why it matters for Hermes:** S7 (the run's trace). Every live number carries its profile. A changed profile needs a new [[baseline]].

**Related:** [[openai-compatible-api]] · [[trace]] · [[baseline]] · [[benchmark]]

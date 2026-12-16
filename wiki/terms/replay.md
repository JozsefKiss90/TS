---
term: replay
aliases:
  - replay gateway
  - ReplayGateway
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

# replay

A replay answers a model call from a recording, and refuses any call that differs from the recorded one.

`RecordingGateway` wraps any adapter and keeps each call with its result. `ReplayGateway` reads that list back. It compares each call with the recorded one and throws `recording request mismatch` on any difference.

**In [[lesson-0028-the-local-gateway|lesson 0028]]:** five live exchanges with `llama-server` left a wire file and a replay file each. A test serves each wire file to the adapter, and the adapter returns the recorded result.

**Why it matters for Hermes:** S7 (the run's trace). Hermes can check a recorded live call again offline, with no GPU and no network.

**Related:** [[fixture]] · [[seeded-fake]] · [[test-double]] · [[model-profile]]

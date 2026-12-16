---
term: slot
aliases:
  - server slot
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

# slot

One place in `llama-server` where one request runs.

The lab's server starts with one slot, so one request runs at a time. `GET /slots` reports each slot's `is_processing` flag. Lab 17's preflight refuses to start a live run while the slot is busy.

**In [[lesson-0028-the-local-gateway|lesson 0028]]:** the capture aborted a streamed reply after 200 characters of progress and polled `GET /slots`. The slot was idle 106 ms after the abort, after two busy polls. That is one sample.

**Why it matters for Hermes:** S6 (budget enforcement). An abort must stop the generation on the server, not only the client's reading. A busy slot would delay the next job.

**Related:** [[cancellation]] · [[openai-compatible-api]] · [[partial-artifact]]

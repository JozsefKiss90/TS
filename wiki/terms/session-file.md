---
term: session file
aliases:
  - CLI session file
type: glossary-term
lesson: "0031"
phase: 5
category: sdk-layer
status: introduced
introduced: 2026-12-17
tags:
  - glossary
  - sdk-layer
---

# session file

The CLI's own record of one conversation, one JSON line per step, in its home folder.

Qwen Code CLI 0.30.5 writes it to `.qwen/projects/<folder>/chats/<session id>.jsonl`. The SDK option `resume` starts a new CLI process from it. The format is the CLI's, not Hermes's: a reply is `"role": "model"` with `parts`.

**In [[lesson-0031-adopt-wrap-or-keep|lesson 0031]]:** a held call that lab 18 stops is written into the session file as `"status": "cancelled", "executionStatus": "not_started"`. The CLI then sends one more model call, and writes that reply too. Hermes's [[trace]] ends `retry_later` with one reply line. The two records disagree.

**Why it matters for Hermes:** S5 (the loop iterates). A [[parked-run|parked run]] needs one record that says the job waits. A session file is a second record that Hermes does not own.

**Related:** [[agent-sdk]] · [[checkpoint]] · [[parked-run]] · [[trace]] · [[orphan-process]]

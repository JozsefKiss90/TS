---
term: orphan process
aliases:
  - orphaned process
  - orphan
type: glossary-term
lesson: "0031"
phase: 5
category: protocol
status: introduced
introduced: 2026-12-17
tags:
  - glossary
  - protocol
---

# orphan process

A process whose parent has exited. The operating system gives it a new parent, and it keeps running.

On Linux the new parent is `init` or a subreaper, such as the user's `systemd`. Nothing tells an orphan to stop. Its open files and network connections stay open.

**In [[lesson-0031-adopt-wrap-or-keep|lesson 0031]]:** a deadline abort in the middle of a model call ended the Hermes job at 4.0 s. The Qwen Code CLI kept running as an orphan, and the model server saw no disconnect in the 60 s watched. Lab 18's `processesIn(folder)` finds it by its working folder, because the SDK exposes no process id.

**Why it matters for Hermes:** S6 (budget enforcement). A stop that does not reach the model server leaves the GPU working for a job that has ended.

**Related:** [[agent-sdk]] · [[cancellation]] · [[session-file]]

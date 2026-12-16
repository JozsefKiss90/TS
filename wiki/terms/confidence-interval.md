---
term: confidence interval
aliases:
  - Wilson interval
  - Wilson score interval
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

# confidence interval

A range, computed from n trials, that likely holds a task's true [[pass-rate|pass rate]].

Lab 16's `wilson(passed, n)` returns Wilson's 95% interval. It stays inside 0 to 1, and it is not empty at 0 of 20 or at 20 of 20. At n = 20, a pass count of 0 gives 0 to 0.161, and 20 gives 0.839 to 1.

**In [[lesson-0029-the-first-live-benchmark|lesson 0029]]:** the first [[series]] sets one interval per task. A later series fails the live gate when a task's pass rate falls outside its interval.

**Why it matters for Hermes:** S9 (scoring against golden tasks). A live model gives a rate, not a fixed answer, so the gate compares rates.

**Related:** [[pass-rate]] · [[series]] · [[regression-gate]] · [[baseline]]

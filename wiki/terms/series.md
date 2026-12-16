---
term: series
aliases:
  - live series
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

# series

One full run of a [[benchmark]] on a live model: every task, 20 trials each, written to a new folder.

Lab 17's `pnpm live --local-only` writes one series. The folder holds `series.json` with the [[trial]] results and the [[protocol-validity|protocol]] counts, `measurements.json` with tokens and time per trial, and one recording per trial. The runner refuses a folder that already exists.

**In [[lesson-0029-the-first-live-benchmark|lesson 0029]]:** three series ran one after another on Qwen3.8-27B. ADR 0005's rule compares the second and third series with the first.

**Why it matters for Hermes:** S9 (scoring against golden tasks). A live [[baseline]] rests on three series, not on one.

**Related:** [[benchmark]] · [[trial]] · [[confidence-interval]] · [[baseline]]

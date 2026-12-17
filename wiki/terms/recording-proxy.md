---
term: recording proxy
aliases:
  - wire proxy
  - startWireProxy
type: glossary-term
lesson: "0030"
phase: 5
category: hermes
status: introduced
introduced: 2026-12-17
tags:
  - glossary
  - hermes
---

# recording proxy

A local HTTP server between a client and the model server that forwards every request unchanged and keeps a copy.

Lab 18's `startWireProxy` keeps each model call's request, wall time and GPU time. It also feeds the reply bytes to lab 17's parser, which judges [[protocol-validity|protocol validity]] and counts tokens.

**In [[lesson-0030-the-agent-sdk-evaluated|lesson 0030]]:** the [[agent-sdk|agent SDK]] calls the model itself, so no [[model-gateway]] adapter sees the calls. The proxy counts them on the wire and checks that the trace shows every one.

**Why it matters for Hermes:** S7 (the trace). A call the trace does not show is a cost nobody can explain.

**Related:** [[replay]] · [[fixture]] · [[protocol-validity]] · [[agent-sdk]]

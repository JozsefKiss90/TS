---
type: "query"
date: "2026-12-11T00:14:01.426807+00:00"
question: "Explain LangGraph and Graph Orchestration in lessons 0017–0021 and labs 12–13."
contributor: "graphify"
outcome: "useful"
source_nodes: ["WorkflowGraph", "graphForSpec()", "runGraph()", "Native interrupt and Command resume", "ADR 0001 — Skip LangGraph.js, keep the port"]
---

# Q: Explain LangGraph and Graph Orchestration in lessons 0017–0021 and labs 12–13.

## Answer

Expanded from graph vocabulary: workflow graph spec admission interpreter walker handler engine checkpoint interrupt resume skip. Focused BFS confirmed extracted graphForSpec to admitWorkflowGraph, drive to runGraph, and runGraph to findOpenEdge calls. Verified source and ADR0001: retain native interpreter, file checkpoints, derived queue and engine port; lab13 LangGraph remains evaluation-only. The runner delegates traversal but retains application guards, handlers, trace and checkpoint saves. Port resume starts a fresh thread from Hermes state; Command resume continues a shared saver/thread and restarts the paused node. Only in-process MemorySaver tested. Fresh focused lab13 tests: 14 passed. Full lab12: 66 passed, 8 missing-fixture failures; concurrent lab13 terminated, so historical 107-pass result not reproduced. Source-backed HTML: graphify-out/explainers/langgraph-and-graph-orchestration.html. Graph connectivity and inferred edges were not treated as runtime proof.

## Outcome

- Signal: useful

## Source Nodes

- WorkflowGraph
- graphForSpec()
- runGraph()
- Native interrupt and Command resume
- ADR 0001 — Skip LangGraph.js, keep the port
# Phase 2: Graph RAG through MCP (part 3) {#graph-rag-through-mcp-phase-2-3}

Lab 11 merges a job's bundles into one Context Pack, and a parse decides whether the job may run. Only an admitted pack reaches the first model turn, and the trace keeps ids, not claims.[](source:lab11-rules)[](source:l16-cost)

- A pack with no items, two snapshots or a repeated id is refused before any model call.[](source:lab11-rules)
- The supervisor checks that the pack answers the spec's queries and no others.[](source:l16-fifth)
- The pack sits in the first turn, so every model call pays for it again.[](source:l16-cost)

@answer scope="Lesson 0016 · lab 11 · the Context Pack, its admission and its cost"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source lab11-rules title="context-pack.ts: the pack schema and its admission parse" path=hermes-sdk-lab/11-evidence-in-the-loop/src/context-pack.ts lines=56:130
@source lab11-dispatch title="context-pack.ts: renderPack and packForDispatch" path=hermes-sdk-lab/11-evidence-in-the-loop/src/context-pack.ts lines=182:224
@source lab11-part-d title="main.ts: part d, each rule broken on purpose" path=hermes-sdk-lab/11-evidence-in-the-loop/src/main.ts lines=203:267
@source lab11-stdio title="main.ts: assembleOverStdio and part a" path=hermes-sdk-lab/11-evidence-in-the-loop/src/main.ts lines=67:104
@source lab11-part-c title="main.ts: part c, no pack and no dispatch" path=hermes-sdk-lab/11-evidence-in-the-loop/src/main.ts lines=160:201
@source lab11-over-stdio title="mcp-evidence.ts: overStdio and close" path=hermes-sdk-lab/11-evidence-in-the-loop/src/mcp-evidence.ts lines=26:66
@source l16-fifth title="Lesson 0016, section 2: the fifth rule" path=lessons/0016-evidence-enters-the-loop.html lines=133:157
@source l16-cost title="Lesson 0016, section 3: where the pack lands and what it costs" path=lessons/0016-evidence-enters-the-loop.html lines=158:221
@source l16-status title="Lesson 0016, section 3: the status table" path=lessons/0016-evidence-enters-the-loop.html lines=222:236

## Which rules decide whether a pack is admitted? {#graph-rag-through-mcp-phase-2-ae7e82bc}

A **Context Pack** is the admitted evidence a job is dispatched with. Lab 11 builds it from the merged answers to the spec's evidence queries.[](source:lab11-rules)

@workflow id=pack-admission title="From candidate to what the supervisor gets"
| candidate | Merged candidate | backend |
| admit | Pack admitted? | security |
| stop | Reasons, no dispatch | external |
| split | Split for dispatch | backend |
| text | Rendered text | backend |
| ref | Trace reference | database |
| candidate > admit | |
| admit > stop | no |
| admit > split | yes |
| split > text | |
| split > ref | |

@steps id=pack-admission-steps
| s-candidate | Merged candidate | The assembler keeps the first item for a repeated id, records every query, and types the result `unknown`. | pack-admission | candidate |
| s-admit | Pack admitted? | `admitContextPack` parses with `ContextPackSchema`. It returns the pack or the reasons, and never throws. | pack-admission | admit |
| s-stop | Reasons, no dispatch | The rejections name each broken rule. The job spends no tokens. | pack-admission | stop |
| s-split | Split for dispatch | `packForDispatch` returns five fields: `text`, `queries`, `snapshot`, `assembledAt` and `ids`. | pack-admission | split |
| s-text | Rendered text | One line per item, with id, claim, label and sources, then two lines that ask the model to cite an id. | pack-admission | text |
| s-ref | Trace reference | The queries, the snapshot and the ids. The supervisor never sees an item or a label. | pack-admission | ref |

| Rule | Why the pack needs it |
| --- | --- |
| `items` has at least one entry | A job that asked and got nothing must not run on guesses.[](source:lab11-rules) |
| Every query row names one snapshot | Two snapshots may contradict each other, and the pack could not say which one the job believed. |
| Each id appears once | A repeat pays twice in tokens and reads as two independent confirmations. |
| Every item passes the evidence schema | The pack nests `EvidenceItemSchema`, so the two-sources rule runs here without a second copy. |

Two rules are field rules and two are refinements, because no single field is wrong on its own. This parse returns the same union shape as `admitTaskSpec` from lesson 0007.[](source:lab11-rules)

Part d of the lab builds one bad candidate per rule by hand, typed `unknown`, so the parse is the only judge.[](source:lab11-part-d)

## How does a job assemble its pack over stdio? {#graph-rag-through-mcp-phase-2-2b86569d}

`assembleOverStdio` spawns the lab 10 server, assembles the pack, admits it, and closes the client in a `finally` block.[](source:lab11-stdio)

@sequence id=pack-over-stdio title="One job assembles its pack over stdio"
| actor job | Lab 11 job | external |
| actor adapter | McpEvidenceAdapter | backend |
| actor server | Lab 10 server process | backend |
| job | adapter | overStdio |
| adapter | server | spawn, then initialize |
| job | adapter | search, once per query |
| adapter | server | tools/call search_evidence |
| server | adapter | structuredContent | return |
| adapter | job | parsed bundle | return |
| job | adapter | close |
| adapter | server | pipe closed, process ends | dashed |

`overStdio` starts the server with `process.execPath`, `tsx` and the lab 10 folder, so no shell is needed.[](source:lab11-over-stdio) A refused pack prints its reasons, and `assembleOverStdio` returns `null`.[](source:lab11-stdio)

Part c needs no server and no mock. A fake model counts the calls across three faults.[](source:lab11-part-c)

| Fault in part c | What the supervisor does |
| --- | --- |
| The spec names queries and no pack arrives | It ends the job before the first model call.[](source:lab11-part-c) |
| A well-formed pack answers other queries | It ends the job, because the pack is not this job's. |
| A spec with no queries receives a pack | It ends the job, because nobody asked for evidence. |

## Where does the pack land, and what does it cost? {#graph-rag-through-mcp-phase-2-1631e2a9}

The pack goes into the first user message, ahead of the operator's instruction. It is not a system prompt and not a tool result.[](source:l16-cost)

@architecture id=pack-destinations title="Text to the model, a reference to the trace"
| pack | Admitted pack | backend |
| turn | First turn | backend |
| model | Model calls 1 to n | external |
| event | evidence_used event | database |
| graph | Knowledge graph | database |
| pack > turn | text |
| pack > event | ids |
| turn > model | resent |
| event > graph | ids and snapshot |

The supervisor holds a fifth rule that the schema cannot hold, because the schema never sees the spec. The pack must answer the spec's queries, in that order, and no others. A failure ends at `no_evidence` with 0 model calls.[](source:l16-fifth)

The audit job ran once with the pack and once without it, against the mock.[](source:l16-cost)

| Run | Calls and tokens | Input tokens per call |
| --- | --- | --- |
| With 509 characters of pack | 2 calls, 494 tokens | 162, then 248 |
| Without the pack | 2 calls, 236 tokens | 33, then 119 |
| The pack's own cost | 258 tokens | 129, then 129 |

Every call resends the whole transcript, so every call pays the 129 tokens again. The mock estimates one token per four characters, so 129 is its arithmetic.[](source:l16-cost)

The `evidence_used` event holds queries, a snapshot, ids and a character count, and no claim text. The ids and the snapshot are enough to read the claims back from the graph.[](source:l16-cost)

| Term | What it is | Who owns it |
| --- | --- | --- |
| `EvidenceItem` | One claim with its provenance | The evidence schema, lesson 0014[](source:l16-cost) |
| `EvidenceBundle` | One query's answer, with who assembled it | The MCP tool |
| Context Pack | One job's merged, admitted evidence | The assembler, before dispatch |
| `evidence_used` | The reference to a pack, in one trace line | The trace, lesson 0011 |

| Capability | Status, and the lab or record that holds it |
| --- | --- |
| One tool, one resource and one template over an eight-node graph | Implemented in lab 09, per lesson 0013. |
| The evidence schema, the `KnowledgeGraph` port and one adapter over a JSON export | Implemented in lab 10, per lesson 0014. |
| A scripted client, the server as a function of its port, and recorded bundles | Implemented in lab 10, per lesson 0015. |
| Pack assembly over MCP, four rules in the schema and one in the supervisor | Implemented in lab 11, per lesson 0016.[](source:l16-status) |
| The pack in the first turn, and its reference in the trace | Implemented in lab 11, per lesson 0016. |
| A Python program that writes the export file | Planned, per `MISSION.md` as lesson 0014 cites it. The export file is a hand-written stand-in. |
| The real `dev_graph` behind a typed Python port | Planned, per `MISSION.md` as lesson 0013 cites it. |
| The five confidence labels and their rules | Accepted in the `CLAUDE.md` of `dev_graph`, per lesson 0014. |
| A typed pack of canonical nodes and code truth, marked admitted | Accepted in `hermes-job-control-plane.md`, per lesson 0016. |
| Nine admissibility checks and an assembly protocol of eight steps | Accepted in the same record and scaffolded as a component. Lab 11 has four rules and one step, per lesson 0016. |

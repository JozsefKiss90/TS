# Phase 2: Graph RAG through MCP (part 2) {#graph-rag-through-mcp-phase-2-2}

Every evidence item carries provenance and a confidence label, and three checks test an answer between the tool function and a typed bundle. Only two of the three run the cross-field rule.[](source:l15-checks)[](source:lab10-evidence)

- The JSON Schema in the list reply cannot express the rule that `confirmed` needs two sources.[](source:lab10-evidence-test)
- The adapter parses the export in `dev_graph`'s spellings and translates each row once.[](source:lab10-export)
- The loop's evidence port has one method, and its MCP adapter parses every answer again.[](source:lab11-mcp)

@answer scope="Lessons 0014 to 0016 · labs 10 and 11 · the evidence schema, its adapters and its checks"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source lab10-evidence title="evidence.ts: the evidence schema" path=hermes-sdk-lab/10-graph-evidence/src/evidence.ts lines=1:115
@source lab10-evidence-test title="evidence.test.ts: the schema on its own" path=hermes-sdk-lab/10-graph-evidence/tests/evidence.test.ts lines=1:115
@source lab10-client title="client.ts: the scripted client" path=hermes-sdk-lab/10-graph-evidence/src/client.ts lines=1:59
@source lab10-export title="export-adapter.ts: the export schema, the adapter and the translation" path=hermes-sdk-lab/10-graph-evidence/src/export-adapter.ts lines=1:156
@source lab10-export-test title="export-adapter.test.ts: the adapter under good and broken bytes" path=hermes-sdk-lab/10-graph-evidence/tests/export-adapter.test.ts lines=1:94
@source lab10-json-search title="export-adapter.ts: JsonExportAdapter.search" path=hermes-sdk-lab/10-graph-evidence/src/export-adapter.ts lines=109:126
@source lab10-fake-search title="fake-graph.ts: FakeKnowledgeGraph.search" path=hermes-sdk-lab/10-graph-evidence/src/fake-graph.ts lines=38:50
@source lab11-mcp-search title="mcp-evidence.ts: McpEvidenceAdapter.search" path=hermes-sdk-lab/11-evidence-in-the-loop/src/mcp-evidence.ts lines=48:60
@source lab11-scripted title="context-pack.test.ts: ScriptedGraph" path=hermes-sdk-lab/11-evidence-in-the-loop/tests/context-pack.test.ts lines=95:102
@source lab11-port title="context-pack.ts: the EvidencePort and the assembler" path=hermes-sdk-lab/11-evidence-in-the-loop/src/context-pack.ts lines=41:180
@source lab11-mcp title="mcp-evidence.ts: McpEvidenceAdapter" path=hermes-sdk-lab/11-evidence-in-the-loop/src/mcp-evidence.ts lines=1:66
@source lab11-mcp-test title="mcp-evidence.test.ts: the evidence path with only the graph faked" path=hermes-sdk-lab/11-evidence-in-the-loop/tests/mcp-evidence.test.ts lines=1:91
@source lab11-pack-test title="context-pack.test.ts: assembly over the port" path=hermes-sdk-lab/11-evidence-in-the-loop/tests/context-pack.test.ts lines=87:161
@source lab11-grounded-test title="loop-grounded.test.ts: the loop, grounded" path=hermes-sdk-lab/11-evidence-in-the-loop/tests/loop-grounded.test.ts lines=1:53
@source lab10-stdio-test title="client-stdio.test.ts: the one test that spawns" path=hermes-sdk-lab/10-graph-evidence/tests/client-stdio.test.ts lines=1:36
@source lab10-fake-test title="fake-graph.test.ts: the fake on its own" path=hermes-sdk-lab/10-graph-evidence/tests/fake-graph.test.ts lines=1:36
@source lab10-helpers title="helpers.ts: one well-formed item" path=hermes-sdk-lab/10-graph-evidence/tests/helpers.ts lines=1:19
@source l14-out-parse title="Lesson 0014, section 3: the parse on the way out" path=lessons/0014-evidence-with-provenance.html lines=176:242
@source l15-memory title="Lesson 0015, section 2: the same server, no pipe" path=lessons/0015-test-it-without-an-llm.html lines=104:158
@source l15-checks title="Lesson 0015, section 3: three checks on one answer" path=lessons/0015-test-it-without-an-llm.html lines=159:199

## What does an evidence item carry? {#graph-rag-through-mcp-phase-2-bdc99bc6}

An **evidence item** is one claim from the knowledge graph, packaged with its provenance. **Provenance** is the record of a claim's origin: who backs it, which activity produced it, and what it came from.[](source:lab10-evidence)

@erd id=evidence-shape title="The evidence schema in lab 10"
| entity bundle | EvidenceBundle |
| entity item | EvidenceItem |
| entity prov | Provenance |
| entity source | Source |
| bundle.query | string | |
| bundle.assembledAt | datetime | |
| bundle.assembledBy | adapter and snapshot | |
| item.id | string | pk |
| item.claim | string | |
| prov.generatedBy | activity and time | |
| prov.derivedFrom | list of strings | |
| prov.confidence | one of five labels | |
| source.kind | one of seven kinds | |
| source.ref | string | |
| bundle > item | one:many | items |
| item > prov | one:one | provenance |
| prov > source | one:many | sources |

The schema keeps three relations from the PROV-DM standard, each as one field.[](source:lab10-evidence)

| PROV-DM relation | Field | Question it answers |
| --- | --- | --- |
| `wasAttributedTo` | `sources`, at least one | Who stands behind the claim? |
| `wasGeneratedBy` | `generatedBy` | Which activity produced it, and when? |
| `wasDerivedFrom` | `derivedFrom`, default empty | Which earlier record was it made from? |

A **derivation** is the link from a record to the earlier record it was made from. **Confidence** is a label from a closed list that says how well a claim is supported. It is not a probability, and the schema refuses `0.9`.[](source:lab10-evidence-test)

A **refinement** is a schema rule that runs after every field's type passes. `ProvenanceSchema` has one: a `confirmed` item needs at least two sources.[](source:lab10-evidence)

The tests convert the bundle schema to JSON Schema. The result holds `"confirmed"` and `"minItems":1`, and it does not hold the two-sources message.[](source:lab10-evidence-test) So `client.ts` parses `structuredContent` with `EvidenceBundleSchema` on its own side of the wire.[](source:lab10-client)

## How does the adapter turn an export row into an item? {#graph-rag-through-mcp-phase-2-fa5a3238}

An **adapter** is a class that implements a port by translating between the domain's words and one dependency's words. `JsonExportAdapter` implements `KnowledgeGraph` over a JSON file that the Python side writes.[](source:lab10-export)

@workflow id=export-translation title="From export file to admitted items"
| file | Export file | database |
| parse | Export parse | security |
| translate | Translate each row | backend |
| check | Item schema parse | security |
| entries | Adapter entries | backend |
| file > parse | |
| parse > translate | |
| translate > check | |
| check > entries | |

@steps id=export-translation-steps
| s-file | Export file | `data/graph-export.json` stands in for the export of `dev_graph`. Bytes from another program are untrusted. | export-translation | file |
| s-parse | Export parse | `parseExport` checks the file against `ExportSchema`, written in `dev_graph`'s spellings such as `canonical_id` and `source_paths`. | export-translation | parse |
| s-translate | Translate each row | `toItem` makes three translations, and the confidence label crosses unchanged. | export-translation | translate |
| s-check | Item schema parse | The constructor parses every item. A row marked `confirmed` with one source throws before any query can return it. | export-translation | check |
| s-entries | Adapter entries | Each entry keeps the row and its item. Search matches on the row and answers with the item. | export-translation | entries |

| Export field | Item field |
| --- | --- |
| `source_paths` and `related_decisions` | `sources`, with kinds `code` and `adr`[](source:lab10-export) |
| `exported_at` | `generatedBy`, with activity `graph-export` |
| The snapshot name and `canonical_id` | `derivedFrom`, such as `dev-graph-2026-09-09#MOD-001` |

The tests break the bytes on purpose. `confidence: "probably"` is refused at `nodes[0].confidence`, and a file with no snapshot name is refused.[](source:lab10-export-test) All eight rows translate, and a search for `gate` returns MOD-001, MOD-003 and MOD-005.[](source:lab10-export-test)

## Which objects answer a search, and how do they differ? {#graph-rag-through-mcp-phase-2-5d1f354f}

Four classes have a `search(query, limit)` method that returns a bundle. Each one answers a miss with an empty items list.

| Implementation | Matches on | What else it does |
| --- | --- | --- |
| `JsonExportAdapter.search` | The row's id, slug and title[](source:lab10-json-search) | Stamps the bundle with its own name, the snapshot and the injected clock. |
| `FakeKnowledgeGraph.search` | The item's id and claim[](source:lab10-fake-search) | Records every query in order. It parses nothing. |
| `McpEvidenceAdapter.search` | Whatever the server's graph matches[](source:lab11-mcp-search) | Sends one `tools/call`, throws on `isError`, and parses `structuredContent`. |
| `ScriptedGraph.search`, a test class | A fixed answer per query[](source:lab11-scripted) | Records each query with its limit. |

`McpEvidenceAdapter` treats an in-band refusal as a fault, not a miss. A server that refuses its own answer has a broken surface, and the assembler turns the throw into a rejection.[](source:lab11-mcp-search)

## How does the loop's evidence port reach the server? {#graph-rag-through-mcp-phase-2-d66a27a6}

An **evidence port** is the port the loop asks for evidence: a query in, a bundle of evidence items out. `EvidencePort` has one method, where `KnowledgeGraph` has three, because a job asks only questions before it plans.[](source:lab11-port)

An **MCP client** is a program that connects to one server over a transport and calls what it serves. `McpEvidenceAdapter` holds one `Client` and implements `EvidencePort` with it.[](source:lab11-mcp)

`assembleContextPack` asks the port once per spec query, at the spec's limit. A port that throws becomes a rejection that names the query, so the job ends with a classified outcome.[](source:lab11-port)[](source:lab11-pack-test)

| Test file | What it proves |
| --- | --- |
| `mcp-evidence.test.ts` | A real client and server over the in-memory pair, with only the graph faked. Two queries assemble a pack, and an overclaimed item becomes a rejection.[](source:lab11-mcp-test) |
| `loop-grounded.test.ts` | The same path feeds `runTask`, with a fake model and no network, key or pipe.[](source:lab11-grounded-test) |
| `client-stdio.test.ts` | One spawned server answers the handshake and the tool, and its process ends with the pipe.[](source:lab10-stdio-test) |
| `fake-graph.test.ts` | The fake stamps its own name, records each query, and misses with an empty bundle.[](source:lab10-fake-test) |

The tests share one item builder. It makes a `single-source` item with one `code` source, and a test may pass `confirmed` to build an overclaimed item.[](source:lab10-helpers)

## Which checks test one answer, and which run the cross-field rule? {#graph-rag-through-mcp-phase-2-7b69d79c}

Three checks stand between the tool function and a typed bundle. The SDK client's check compares against JSON Schema, so it cannot see the two-sources rule.[](source:l15-checks)

@workflow id=three-checks title="Three checks between the tool function and a bundle"
| fn | Tool function returns bundle | backend |
| g1 | Server output parse | security |
| refused | isError result | external |
| wire | Frame on transport | backend |
| g2 | SDK client check | security |
| g3 | Client Zod parse | security |
| bundle | EvidenceBundle | backend |
| fn > g1 | |
| g1 > refused | refused |
| g1 > wire | admitted |
| wire > g2 | |
| g2 > g3 | unknown |
| g3 > bundle | |

| Check | Compares against | Runs the refinement? |
| --- | --- | --- |
| The server's output parse | The Zod schema, after the tool function | Yes, and it refuses in-band[](source:l15-checks) |
| The SDK client's check, inside `callTool` | The JSON Schema from `tools/list` | No. JSON Schema cannot state the rule. |
| Your parse of `structuredContent` | The Zod schema, imported | Yes. It also narrows `unknown` to a bundle. |

A tool function that dropped `assembledBy` returned `isError: true` with an output validation message. The malformed answer never reached the client as data.[](source:l14-out-parse)

A fake made the first check testable without an edit to the server. It held a `confirmed` item with one source, and the server refused the whole answer in-band.[](source:l15-checks)

| Channel | Time measured | What it proves |
| --- | --- | --- |
| In-memory pair | 141 ms for five tests | The tool function and the protocol[](source:l15-memory) |
| Stdio child process | 1,130 ms for one test | Spawn, stdout carrying only frames, and shutdown |

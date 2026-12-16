# Phase 2: Graph RAG through MCP {#graph-rag-through-mcp-phase-2}

Lab 09 serves a small graph as an MCP tool in its own process. Lab 10 puts the evidence server on a port, so the same server runs over a JSON export or over a fake.[](source:lab09-server)[](source:lab10-build)[](source:lab10-wiring)

- A client learns the tool's argument shape from the wire, because the SDK sends the Zod schema as JSON Schema.[](source:l13-frames)
- `buildServer` takes the graph as an argument, so a test passes a fake and an in-memory channel.[](source:lab10-build)
- Lab 10 records real answers to files and parses each file again before a test replays it.[](source:lab10-fixtures)

@answer scope="Lessons 0013 to 0015 · labs 09 and 10 · server side of the evidence surface"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source lab09-graph title="graph.ts: the eight-node stand-in graph" path=hermes-sdk-lab/09-mcp-server/src/graph.ts lines=1:40
@source lab09-server title="server.ts: one tool, one resource, one template" path=hermes-sdk-lab/09-mcp-server/src/server.ts lines=1:92
@source l13-surface title="Lesson 0013, section 1: the tool leaves the process" path=lessons/0013-mcp-anatomy.html lines=29:103
@source l13-frames title="Lesson 0013, section 2: frames, not requests" path=lessons/0013-mcp-anatomy.html lines=104:156
@source lab10-recorder title="record-fixtures.ts: the recorder" path=hermes-sdk-lab/10-graph-evidence/src/record-fixtures.ts lines=1:52
@source lab10-fixtures title="fixtures.ts: the recorded-call schema and loader" path=hermes-sdk-lab/10-graph-evidence/src/fixtures.ts lines=1:46
@source lab10-fixtures-test title="fixtures.test.ts: parse on read, then replay" path=hermes-sdk-lab/10-graph-evidence/tests/fixtures.test.ts lines=1:86
@source lab10-bundle title="evidence.ts: the bundle schema" path=hermes-sdk-lab/10-graph-evidence/src/evidence.ts lines=93:107
@source lab10-port title="graph-port.ts: the KnowledgeGraph port" path=hermes-sdk-lab/10-graph-evidence/src/graph-port.ts lines=1:27
@source lab10-build title="build-server.ts: the server as a function of its port" path=hermes-sdk-lab/10-graph-evidence/src/build-server.ts lines=1:83
@source lab10-wiring title="server.ts: the wiring" path=hermes-sdk-lab/10-graph-evidence/src/server.ts lines=1:23
@source lab10-json title="export-adapter.ts: the JsonExportAdapter class" path=hermes-sdk-lab/10-graph-evidence/src/export-adapter.ts lines=77:135
@source lab10-fake title="fake-graph.ts: FakeKnowledgeGraph" path=hermes-sdk-lab/10-graph-evidence/src/fake-graph.ts lines=1:59
@source lab10-inmemory title="server-in-memory.test.ts: the server under a real client" path=hermes-sdk-lab/10-graph-evidence/tests/server-in-memory.test.ts lines=1:92

## What does lab 09 serve, and over which channel? {#graph-rag-through-mcp-phase-2-a1e2f04b}

**MCP** is an open protocol under which a program serves tools and data to any client that connects. Lab 09 serves eight nodes from `graph.ts`. The nodes stand in for `dev_graph`, which stays on the Python side.[](source:lab09-graph)

@architecture id=lab09-surface title="What the lab 09 server serves"
| client | Client process | external |
| server | dev-graph-mini | backend | source:lab09-server |
| tool | search_nodes tool | backend |
| index | Index resource | database |
| template | Node template | database |
| graph | Eight-node graph | database | source:lab09-graph |
| client > server | stdio |
| server > tool | |
| server > index | |
| server > template | |
| tool > graph | |
| index > graph | |
| template > graph | |

A **transport** is the channel that carries protocol messages between one client and one server. Lab 09 uses the standard-io transport. The client starts the server as a child process and owns its lifetime.[](source:lab09-server)

A **resource** is data a server publishes under a URI, for a client to read by its own choice. A tool runs when a model asks for an action. The graph index is a resource, so a lookup spends no model turn.[](source:lab09-server)

| Registration | What it serves |
| --- | --- |
| `search_nodes` tool | The id, title and status of each node that matches. A miss is a normal result with the text `no nodes match`.[](source:lab09-server) |
| `graph://index` resource | Every node id, one per line, as `text/plain`. |
| `graph://node/{id}` template | One node as JSON. An unknown id throws, and the client gets a protocol error. |

The transport owns stdout. Every byte the server writes there must be a protocol message, so the server writes its own notes to stderr.[](source:lab09-server)

## What crosses the pipe between client and server? {#graph-rag-through-mcp-phase-2-dcec1fa3}

**JSON-RPC** is the message format MCP borrows: one JSON object per message, named by method, matched to its answer by id. On the standard-io transport, one frame is one line.[](source:l13-frames)

@sequence id=handshake-frames title="The handshake, then requests"
| actor client | Client | external |
| actor server | Server child process | backend |
| client | server | initialize, id 1 |
| server | client | capabilities and server name, id 1 | return |
| client | server | initialized notification |
| client | server | tools/list, id 2 |
| server | client | the Zod schema as JSON Schema, id 2 | return |
| client | server | tools/call search_nodes, id 3 |
| server | client | content blocks, or isError, id 3 | return |

Requests flow only after the handshake. The `tools/list` reply carried the `minLength`, the default and the `required` list that the SDK generated from the Zod schema.[](source:l13-frames)

The answers came back as ids 1, 2, 5, 6, 4, 3 in one measured run. Tool functions are async and finish when they finish. A response belongs to its request by id, never by position.[](source:l13-frames)

Failure uses two channels. A bad argument returns a normal result with `isError: true`, so a model can read the refusal. An unknown resource URI returns a JSON-RPC error object, which the client must handle.[](source:l13-frames)

| Layer | Lesson 0008 tool | Lab 09 tool |
| --- | --- | --- |
| Schema author | Hermes, in `tools.ts`[](source:l13-surface) | The server, at `registerTool` |
| Where the schema goes | To the provider, in every request | To any client that sends `tools/list` |
| Argument check | Hermes's Zod parse | The server SDK's parse, before the tool function |
| Tool function | Inside Hermes | Inside the server process |
| Decision to call | The model, through a tool use block | Unchanged in kind: whichever client drives the wire |

## How does lab 10 record evidence answers and replay them? {#graph-rag-through-mcp-phase-2-24b6a729}

A **fixture** is recorded data that a test replays in place of the live exchange that produced it. Lab 10's fixtures each hold one tool request and the bundle that came back.[](source:lab10-fixtures)

An **in-memory transport** is a pair of linked transports that carry frames between a client and a server in one process. The recorder uses one. The real adapter runs under a real client, with no pipe.[](source:lab10-recorder)

| Stage | What the code does |
| --- | --- |
| Record | `pnpm record` makes three calls: `gate`, `kubernetes`, and `trace` with limit 1. Each answer is parsed with `EvidenceBundleSchema`, then written to `fixtures/`.[](source:lab10-recorder)[](source:lab10-bundle) |
| Pin the clock | The adapter gets a fixed clock. A re-record therefore changes only `recordedAt`, unless the graph or the adapter changed. |
| Load | `RecordedCallSchema` nests the bundle schema, so every rule of the evidence schema runs at load. `loadFixture` throws on a bad file.[](source:lab10-fixtures) |
| Replay | A test builds a fake from the recorded items, snapshot and time, serves it with `buildServer`, and calls the recorded request.[](source:lab10-fixtures-test) |

The tests change a fixture on purpose. A source kind of `blog` is refused at `result.items[0].provenance.sources[0].kind`. MOD-003 edited to `confirmed` with one source is refused with the two-sources message.[](source:lab10-fixtures-test)

A replay returns the recorded items unchanged. One field differs, and the test asserts it: `assembledBy.adapter` now reads `FakeKnowledgeGraph`, because the fake assembled the bundle this time.[](source:lab10-fixtures-test)

## How does one server run over the real export and over a fake? {#graph-rag-through-mcp-phase-2-fb5a7244}

A **port** is an interface the caller owns, written in the caller's own words. `KnowledgeGraph` is the port for the graph. It has three methods: `search`, `node` and `all`.[](source:lab10-port)

@architecture id=evidence-server-port title="One server, two graphs behind the port"
| wiring | server.ts wiring | external | source:lab10-wiring |
| test | In-memory test | external | source:lab10-inmemory |
| build | buildServer | backend | source:lab10-build |
| port | KnowledgeGraph port | security | source:lab10-port |
| json | JsonExportAdapter | backend | source:lab10-json |
| fake | FakeKnowledgeGraph | backend | source:lab10-fake |
| file | Export file | database |
| wiring > build | stdio |
| test > build | in memory |
| build > port | search |
| port > json | |
| port > fake | |
| json > file | |

A miss is an empty bundle, never a throw. "Not in the graph" is an answer the loop must read.[](source:lab10-port)

`buildServer(graph)` registers `search_evidence` with an input schema and with `EvidenceBundleSchema` as its output schema. The tool function returns two channels: text for a model, and `structuredContent` for a client to parse.[](source:lab10-build)

`server.ts` keeps two decisions: which graph stands behind the port, and which transport carries the frames. It is the only file that knows the evidence is a JSON file.[](source:lab10-wiring)

A **fake** is a real, working implementation of a port, and a trivial one. `FakeKnowledgeGraph` answers from a list it was handed, stamps the bundle with its own name, and records every query. It does not parse its items.[](source:lab10-fake)

| In-memory test | What it shows |
| --- | --- |
| The list reply | The output schema travels, with `minItems: 1` and without the two-sources message.[](source:lab10-inmemory) |
| A search for `gate` | `MOD-001` and `MOD-005` come back, and the fake saw the query. |
| A one-source `confirmed` item | The server's output parse refuses the whole answer with `isError: true`. |
| A miss | An empty bundle and no error. |
| A resource read | `MOD-006` comes back as JSON, and an unknown id rejects as a protocol error. |

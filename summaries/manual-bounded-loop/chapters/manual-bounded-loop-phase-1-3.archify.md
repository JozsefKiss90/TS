# Phase 1: The manual bounded loop (part 3) {#manual-bounded-loop-phase-1-3}

Lab 08 runs the Phase 1 loop with no network. A function passed as the SDK client's `fetch` option serves recorded responses, so the real adapter and the real supervisor run under test.[](source:replay)[](source:offline-gw)[](source:capstone)

- The base URL names a host that does not resolve, so any socket attempt would fail a test.[](source:offline-gw)
- The capstone test reproduces the audit job's 217 tokens, 2 model calls and 8 trace events.[](source:capstone)

@answer scope="Lab 08 replay code and tests · status of labs 05 to 08"
@meta locale=en repo_url=https://github.com/JozsefKiss90/TS repo_revision=47a044493becde71515dc0c3546c085a0bdedd80
@source replay title="replay.ts: replayFetch" path=hermes-sdk-lab/08-tested-adapters/src/replay.ts lines=96:127
@source replay-tests title="replay.test.ts: the replay function on an inline exchange" path=hermes-sdk-lab/08-tested-adapters/tests/replay.test.ts lines=25:57
@source offline-gw title="adapter.test.ts: the offline wiring" path=hermes-sdk-lab/08-tested-adapters/tests/adapter.test.ts lines=1:35
@source translations title="adapter.test.ts: the three translations under fixtures" path=hermes-sdk-lab/08-tested-adapters/tests/adapter.test.ts lines=57:125
@source capstone title="loop-offline.test.ts: the whole loop, offline" path=hermes-sdk-lab/08-tested-adapters/tests/loop-offline.test.ts lines=1:69

## How does lab 08 run the loop with no network? {#manual-bounded-loop-phase-1-d11fa5cb}

A **fixture** is recorded data that a test replays in place of the live exchange that produced it. Lab 08's fixtures hold one request and one response each.[](source:replay)

@architecture id=offline-stack title="What runs in the lab 08 capstone test"
| test | loop-offline.test.ts | external |
| sup | runTask | backend |
| adapter | AnthropicModelGateway | backend |
| client | SDK client | backend |
| replay | replayFetch | security |
| fixtures | Recorded exchanges | database |
| test > sup | spec and trace port |
| sup > adapter | complete |
| adapter > client | messages |
| client > replay | fetch |
| replay > fixtures | next response |

`replayFetch` returns a `fetch` function and a `sent` array. Each call serves the next recorded response and keeps a copy of the request the SDK sent. When the script runs out, the call rejects.[](source:replay)[](source:replay-tests)

The offline wiring sets `maxRetries` to 0. A replayed 429 is then classified, instead of retried against a script with nothing left.[](source:offline-gw)

| Adapter translation | What the fixture tests check |
| --- | --- |
| The request | The body matches the recorded body byte for byte. A job with no tools sends no `tools` key.[](source:translations) |
| The reply | The streamed fixture becomes a reply that wants `graph_health`, with 23 and 42 tokens and the id `req_mock_0001`. |
| A drifted reply | A `stop_reason` outside the schema ends as `malformed_reply`. |
| The failures | A recorded 429 becomes `throttled` with 5000 ms, and a 401 becomes `rejected` with status 401. |

The capstone test runs the audit job end to end with an in-memory trace port. The supervisor builds call 2's request from call 1's replayed reply, and that body matches the recording.[](source:capstone) The match holds only if the transcript, the pairing id and the tool output all crossed in order.

| Capability | Status, and the lab that holds it |
| --- | --- |
| A model port with one live adapter and a fake | Implemented in lab 05, per lesson 0006. |
| Spec admission with defaults and the ceiling refinement | Implemented in lab 06, per lesson 0007. |
| Tool calls answered in a loop, with `allowedTools` read twice | Implemented in lab 07, per lesson 0008. |
| A call cap, a token ceiling and a deadline from the spec | Implemented in lab 07, per lesson 0009. |
| Three permission levels, the approval port and the race with the bounds | Implemented in lab 07, per lesson 0010. |
| The trace file, its parse, and resume from it | Implemented in lab 07, per lesson 0011. |
| The loop under fakes and recorded fixtures, with no network | Implemented in lab 08, per lesson 0012. |
| A partial artifact written to `outputPath` | Prepared in lab 07. The report and `job_ended` keep the text, and no lab 07 code writes a file, per lesson 0009. |
| The 80% budget alert sent to an operator | Prepared in lab 07. It is a note in the report, with no operator channel, per lesson 0009. |

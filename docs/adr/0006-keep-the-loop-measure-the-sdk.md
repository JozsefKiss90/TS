# ADR 0006 — Keep the loop in Hermes; keep the SDK as a measured candidate

- **Status:** accepted, 2026-12-17 (user decision, lesson 0031 session)
- **Scope:** this course workspace's Spec-to-Evidence Loop on the pinned local
  profile (ADR 0004). It is a course decision, not a Hermes OS ADR.
- **Answers:** `ROADMAP.md` Phase 5 exit criterion: written adopt/wrap/keep
  decisions for loop, tools, permissions, budgets, deadline, trace and
  evidence, supported by live measurements, and an adopted route that passes
  the live benchmark's own gate. Read narrowly: live series (lessons 0029,
  0030) decide loop and budgets; offline probes on the real CLI against a
  scripted server decide permissions, deadline and trace; tools and evidence
  rest on lesson 0030's run and on reading `sdk-loop.ts`, with no new
  measurement.

## Context

Lesson 0030 put `@qwen-code/sdk` 0.1.56 (bundled Qwen Code CLI 0.30.5) behind
lab 16's `NamedLoop` (lab 18, `sdkLoop`). Lab 18 is a wrap: the CLI runs the
loop and calls the model; Hermes keeps the tools, the approval decision, the
token ceiling, the deadline and the trace. One live `benchmark-v1` series ran
through it on the profile and benchmark of ADR 0005.

Lesson 0031 added two offline probes on the real CLI against a scripted
server, for the two jobs lesson 0030 left open: parking a held call, and a
deadline stop inside a model call.

Versions: `@qwen-code/sdk` 0.1.56, CLI 0.30.5, zod 4.4.3, vitest 3.2.7,
typescript 5.9.3, Node 22.23.5, Linux.

## The three options

| Option | Meaning |
|---|---|
| Adopt | The SDK does the job with its own settings and record. Hermes reads the result. |
| Wrap | The SDK does the job behind a Hermes port. Hermes keeps the bounds, the record and the check that the job ran right (lab 18 as built). |
| Keep | Hermes's own code (lab 12's loop) does the job. The SDK does not run it. ADR 0001 called this option "skip". |

## Evidence

| Measurement | Source | Bears on |
|---|---|---|
| Same pass counts as lab 12 on all four tasks; 138,826 tokens against lab 12's 69,620; 580.9 s wall, 493.4 sampled GPU s. | lesson 0030, `18-agent-sdk/evidence/2026-12-17/` | loop |
| Lab 16's live gate refuses the SDK series: `new_failure:grounded-audit:ends_as_expected`, `new_failure:grounded-audit:within_ceiling`. Lab 12's three series pass it. | `tests/live-evidence.test.ts`, `tests/adr-0006.test.ts` | loop, exit criterion |
| Every `grounded-audit` trial 2,099–2,201 tokens, over the 2,000 ceiling. First grounded call 867–873 input tokens through the SDK, 390 through lab 12: the CLI's added text. The SDK has no token ceiling; lab 18 aborts after a call reports usage. | lesson 0030, `call-usage-1.json` | budgets |
| Lab 07's catalogue ran unchanged over the SDK's in-process MCP server; `gateToolCall` decided every held call. Nothing moved to the SDK. | lesson 0030 | tools |
| A held call with no operator: the job ends `retry_later`; the trace has 1 reply line; the server received 2 calls. The second carries `[Operation Cancelled] Reason: Error: Input closed`. | `tests/park-probe.test.ts` | permissions, trace |
| The CLI's session file records the held call as `"status": "cancelled", "executionStatus": "not_started"`, followed by the model's next reply. A second record of the job, which disagrees with Hermes's trace. | `tests/park-probe.test.ts` | permissions |
| `resume` on that session with an approving `canUseTool`: the tool ran 0 times and `canUseTool` was asked 0 times; the model was asked again. `continueLastTurn()` returned `{ subtype: "continue_last_turn", accepted: false, interruption: "none" }`. | `tests/park-probe.test.ts` | permissions |
| A 4,000 ms deadline inside a never-ending model call: the job ends `out_of_time` within 500 ms of the deadline (4,016–4,023 ms in runs), but the CLI keeps running, its parent no longer the Hermes process, the server keeps sending frames, and the request stays open. No disconnect in 60 s (watched once by hand; the test watches 5 s). Lab 17's own abort freed the slot in 106 ms (lesson 0028). | `tests/deadline-probe.test.ts` | deadline |
| Killing the CLI by its working folder ends the request: a reverted trial edit that called `stopProcesses(home)` at job end made the server see the disconnect at 4,023 ms. | lesson 0031 | deadline (what a wrap fix would cost) |
| SDK messages carry no per-call start time; one reply can arrive as two messages; a call can reach the server with no message (probe 1). The proxy, not the trace, counted it. | lessons 0030, 0031 | trace |
| The evidence-pack check runs in Hermes before dispatch on both routes. | `src/sdk-loop.ts` | evidence |
| The wrap costs 178 code lines in `sdk-loop.ts` (comments and blank lines excluded), an 89 MB bundled CLI, and 81 more package entries in the lockfile (many optional platform packages). | measured 2026-12-17 | all |

## Decision

**Keep, for all seven jobs.** Lab 12's loop runs the loop, the model calls
(through the `ModelGateway` port and lab 17's adapter), the tools, the
permission decision and parking, the token ceiling and call cap, the deadline,
the trace, and the evidence-pack check. `@qwen-code/sdk` is not a dependency
of the loop.

Wrap failed as a whole, not job by job: lab 18 kept every bound in Hermes, and
the CLI's added text and its process still sat inside the wrap.

**Keep the seam.** `NamedLoop` stays the one place a loop plugs in, and lab 18
stays as the test bench: `sdkLoop`, the recording proxy, the gateway server,
the two probes and the offline benchmark. Measuring a newer SDK costs one
offline run and one live series.

**Exit criterion.** The kept route (lab 12's loop) passes lab 16's live gate in
all three series of lesson 0029; the SDK route is refused on the same
benchmark and profile hashes. `tests/adr-0006.test.ts` holds this. The live
baseline was promoted from those same three series (ADR 0005), so lab 12
passing it is expected by construction; the informative half is that the SDK
series, judged by the same baseline, is refused.

## Consequences

- Phase 5 is complete. The live baseline of ADR 0005 stays the judge.
- Lab 18 keeps its pinned SDK in its own `package.json` only.
- Lab 18's `sdkLoop` still leaves an orphaned CLI after a stop inside a model
  call. No live run uses that path today. It is recorded here, not fixed.
- Lesson 0030's footer says the 871/390 first-call counts are not committed;
  they were committed afterwards (`call-usage-1.json`). Lesson 0030 is history
  and is not edited.

## Revisit when

- A CLI release lets a held call wait without being cancelled, so `resume`
  runs it once on approval, with no extra model call.
- A stop through the SDK closes the model request (the SDK kills the CLI, or
  exposes its process id).
- The CLI's added text can be turned off, so `grounded-audit` stays under its
  ceiling, and a live series through the SDK passes the live gate.
- A future SDK is offered for one job only; measure that job behind
  `NamedLoop` with lab 18's probes before any adoption.

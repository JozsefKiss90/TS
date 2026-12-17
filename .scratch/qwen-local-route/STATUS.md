# Local Qwen route — implementation state

Updated 2026-12-10. Source proposal: root `PLAN.md` (left unchanged).

## Implemented

- ADR 0004 accepts D1, D2, D4 and D5 through the owner's implementation request.
- ADR 0005 is a draft with explicit open promotion threshold.
- ROADMAP Phase 5 resequenced; Phase 4 unchanged; Phase 6 remains gated.
- Module graph synchronized; no lessons marked shipped.
- Lab 17: local-only streaming OpenAI-compatible adapter using the unchanged
  port, Zod boundary, failed-tool prefix, abort and progress reporting.
- Complete checked-in profile, canonical hash, optional trace metadata,
  read-only server/idle-slot preflight and $0 local cost row.
- Opt-in sampled GPU-busy integration, explicitly labeled as an estimate.
  Missing instrumentation or any missing sample gives unknown, never fake zero.
- Recording/replay at the port and wire capture in the opt-in live CLI.
- Lab 16 runTrials accepts a trial runner; its default seeded fake is unchanged.
- Separate live rate/failure-mode gate and three-series promotion evaluation.
  Explicit `pnpm live-gate` CLI refuses overwrites. Existing fake baseline
  and its promotion rule are untouched.

## Blocked / pending, in order

1. Done 2026-12-16: the seven lab recordings were committed from the Windows
   workspace (`ebd0841`, via `tools/track-lab-recordings.ps1`). `benchmark-v1`
   hashes to its frozen value; all lab suites pass; `pnpm gate` passes.
2. Done 2026-12-16: the GPU was idle (1–3% busy, 1.3 GB VRAM); the owner
   approved one window; three series ran 21:50–22:15, then the server stopped.
3. Done 2026-12-16 for lesson 0028: five real fixtures in lab 17
   `fixtures/`, one slot-release sample (106 ms). Malformed args, unknown
   tool and context overflow remain synthetic only.
4. Done 2026-12-16: sampled GPU seconds recorded for every call, no null
   samples; ~483 GPU s per ~500 s series. Still an estimate (desktop shares
   the device).
5. Done 2026-12-16: lesson 0028 shipped (HTML, four terms, map, lint 0/0).
   Feedback and say-it answers still to collect.
6. Done 2026-12-16: lesson 0029 shipped. Three series identical
   (capped-audit 20/20, the other three 0/20 on `reports_tool_output`, an
   exact-string grader); protocol 140/140 each. Owner chose 0.05, accepted
   ADR 0005; `benchmark-v1.live-qwen38.json` promoted. Open: a fact-reading
   grader would be a new benchmark (owner decision).
7. Done 2026-12-17: lesson 0030 shipped. `@qwen-code/sdk` 0.1.56 (CLI 0.30.5)
   pinned; lab 18 `sdkLoop` behind NamedLoop; one live series (owner-approved
   GPU window, service stopped after). Same pass counts as lab 12; live gate
   REFUSED on grounded-audit ends_as_expected + within_ceiling (SDK tokens ~2x).
   Held calls cannot park through the SDK. Evidence: 18-agent-sdk/evidence/.
8. Done 2026-12-17: lesson 0031 shipped. ADR 0006 accepted by the owner: keep
   all seven jobs in lab 12's loop; lab 18 stays as the test bench. Two offline
   probes on the real CLI: a held call cannot park (cancelled in the CLI's
   session file, one extra model call, `resume` does not run it); a deadline
   abort leaves an orphaned CLI holding the request open. No GPU used.
9. Phase 6 check with the larger-profile rerun rule. Not started: Phase 6
   opens only on benchmark evidence of a single-agent ceiling.

## Verification

- 47 new tests pass (38 in lab 17, 9 in lab 16).
- Typechecks pass for labs 08/11/12/14/16/17; frozen-lockfile install passes.
- Labs 08 and 11 pass all 50 original tests. Existing failures in labs
  12/14/16 match a separate untouched `HEAD` snapshot exactly: 64 failures and
  fixture-dependent collection errors. Missing original traces are the blocker,
  not a silently changed benchmark.
- Full detail is in the dated NOTES update. No live inference, promoted live
  baseline, SDK adoption or Phase 6 opening is claimed.

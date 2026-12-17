# Teaching notes

## How this user wants to be taught (from handoff, 2026-07-23)
- Short, tightly scoped lessons with one tangible win each; feedback-driven cadence — never generate a large course in advance.
- Every lesson tied to Hermes; no generic TypeScript syntax teaching.
- Retrieval practice with immediate, automatic feedback; quiz options equal length.
- Verify SDK/API behavior against current primary docs before teaching it — SDK examples drift. (In-session: the `claude-api` skill is the authoritative source for Anthropic API/SDK shapes.)
- Use the grilling skill selectively to interrogate specs before implementation exercises — not as a replacement for hands-on teaching.
- Produce a `/handoff` at meaningful session boundaries.
- Glossary: promote terms only after the user demonstrates correct use. Learning records only on evidence or explicit disclosure — coverage is not learning. *(Since 2026-07-23 the glossary is a wiki — capture at `status: introduced`, promote by flipping to `demonstrated`; see Workspace conventions.)*
- Sequence discipline: model client SDK before Agent SDK; single-agent before multi-agent; raw HTTP before SDK (see what's abstracted).

## Decisions (settled in session 1, 2026-07-23)
- `hermes-sdk-lab/` lives **inside this repo** (C:\Code\TS), next to `lessons/`.
- Package manager: **pnpm**.
- Cost route: **mock first, live later** — recorded fixtures and a FakeModelGateway from the start; add live calls once the loop shape is understood. When live calls begin, confirm the auth/billing route first (a Claude subscription does NOT supply API credentials).
- Session sizing: **~45–60 minutes** — each lesson can pair a concept with hands-on coding.

## Still open
- *(nothing — the provider-neutrality question, open since session 1, was decided in lesson 0006; see Update 2026-07-29.)*

## Update 2026-07-23 — glossary wiki + Mermaid diagrams (user request after lesson 0001)
The user asked for two structural additions to the course:
1. **Per-lesson glossary as an Obsidian wiki.** The repo root is an Obsidian vault (`.obsidian/`, DataView enabled). Every lesson's terminology gets one note per term under `wiki/terms/`, wikilinked so the graph view clusters by lesson. Implemented for lesson 0001 (17 terms). The old promotion rule is preserved as metadata, not abandoned: notes are *created* at `status: introduced` when a lesson introduces them, and *promoted* to `status: demonstrated` only on demonstrated correct use.
2. **Supplementary Mermaid diagrams in course material.** Every lesson ships at least one diagram. Mermaid v11 is vendored at `assets/vendor/mermaid.min.js` (offline-capable, pinned). Lesson 0001 now has a sequence diagram of the six responsibilities; its wiki lesson-map has two more.
3. **Lesson 0001 deepened (same day, user request):** new §3 "The response types, up close" — the abridged `Message` interface (`content` block union, `stop_reason`, `usage`), the parse→assert pipeline, and why response types are *compile-time claims about runtime bytes* (SDK shape verified against the claude-api skill). Added a second Mermaid diagram, two classification items, a fourth recall question, and the [[type-assertion]] wiki term.

## Update 2026-07-23 — session 2 (lesson 0002 · lab exercise 01-raw-http)
- **`hermes-sdk-lab/` scaffolded** as a pnpm workspace: root `package.json` holds the shared toolchain (typescript ^5.7 → 5.9.3, tsx ^4.19, @types/node ^22); `pnpm-workspace.yaml` globs `"0*"`; every exercise extends `tsconfig.base.json` (TS 5.9 `tsc --init` baseline: `nodenext`, `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `verbatimModuleSyntax`, `noEmit`). Config files carry teaching comments — keep that style in future exercises.
- pnpm 10+ blocks dependency build scripts by default; esbuild is allowed via `allowBuilds` in `pnpm-workspace.yaml`.
- **Mock server conventions** (exercises 02+ reuse it): port 8787 (`PORT` override), `x-mock-scenario: rate-limit` header simulates 429 + `retry-after`, ~400 ms latency creates the abort window, `request-id` header + `request_id` in error bodies. Shapes verified against the claude-api skill; error **wording** is approximated — say so when teaching from it.
- **pnpm is not yet on the user's machine** (Node 22.14 lives in Program Files → `corepack enable` needs an admin terminal once). `01-raw-http/README.md` documents both routes (corepack / `npm i -g pnpm`); the user picks and runs it. I verified the lab once via `npx pnpm` (install + typecheck + endpoint smoke test all pass; lockfile exists).
- `assets/course.css` gained table styles (reusable component).
- **[[sdk]] recall thread resolved:** the term was already promoted by instruction at the end of session 1 (learning-records/0005) — the session-2 handoff's "collect the retry first" was stale. Do not re-ask; lesson 0002's recall Q4 (raw-runtime vs SDK-compile-time contrast) is designed to verify the definitional gap in passing.

## Update 2026-07-24 — session 3 (lesson 0003 · lab exercise 02-model-client-sdk)
- **`02-model-client-sdk` scaffolded**: `@anthropic-ai/sdk` ^0.113.0 as an exercise-level dependency; `pnpm mock` there runs `../01-raw-http/src/mock-server.ts` unchanged (same port 8787, same gates — the base-URL seam demonstrated); `src/client.ts` ships as a TODO scaffold mirroring exercise 01's style; whole workspace typechecks in the shipped state.
- **SDK behavior verified empirically against the mock before teaching** (claude-api skill + installed `.d.ts` + live runs): 429 with default `maxRetries: 2` → 3 requests / 10.1 s honoring `retry-after: 5`, then `RateLimitError` (`.status`/`.type`/`.requestID`/`.headers`); `maxRetries: 0` → fails in ~17 ms; `timeout: 200` (ms!) vs the mock's 400 ms latency → `APIConnectionTimeoutError` after ~2.1 s and 3 attempts (timeouts ARE retried); abort via `{ signal }` → `APIUserAbortError`, 1 attempt (never retried); `apiKey: null, authToken: null` → client-side "Could not resolve authentication method…" before the wire; resolved `Message` carries `_request_id`; `Model` ends in `(string & {})` so model-id typos compile; `mesages` / missing `max_tokens` are TS2769 compile errors with did-you-mean.
- Lesson 0003 (`0003-the-sdk-absorbs-the-six.html`) + lesson-map note + 4 terms at `introduced`: [[api-client]], [[request-options]], [[typed-error]], [[declaration-file]].
- **[[sdk]] definitional gap — verify here:** lesson 0003 recall Q1 asks for a definition of SDK *without the words "tools" or "platform"* (the stock-definition crutch from learning-records/0005). Q4 (SDK mechanics vs gateway policy) feeds directly into Phase 1's `ModelGateway` design — where the still-open provider-neutrality decision must land.

## Update 2026-07-25 — session 4 (lesson 0004 · lab exercise 03-streaming-and-cancellation)
- **Mock server now speaks SSE**: `"stream": true` in the body → `200 text/event-stream` with the real event grammar (`message_start` skeleton → `ping` → `content_block_start` → 8× `content_block_delta` ~120 ms apart → `content_block_stop` → `message_delta` → `message_stop`; shapes verified against the claude-api skill). Same gates, same fixture — the assembled message is byte-for-byte the JSON path's. Non-streaming paths unchanged (exercise 01 client re-run as regression check).
- **`03-streaming-and-cancellation` scaffolded** (package.json mirrors exercise 02; TODO scaffold in three parts A/B/C; whole workspace typechecks shipped).
- **SDK streaming behavior verified empirically** (SDK 0.113.0 `.d.ts` + live runs): raw `create({stream:true})` → 13 events / ~1.4 s, ping filtered out by `core/streaming.js`; `stop_reason` + real `output_tokens` only in `message_delta` at the end; helper `messages.stream()` → 8 `on("text")` chunks from ~540 ms, `finalMessage()` matches the non-streaming Message **except `_request_id: undefined`** (assembled client-side; id lives on `stream.request_id`); abort at 700 ms → `APIUserAbortError` ~30 ms later, 41/164 chars kept, 2/8 deltas sent, remainder never generated, never retried; `stream.currentMessage` shows the partial with `stop_reason: null`.
- **pnpm 11.17.0 is now installed globally** on the user's machine — the session-2 corepack/npx workaround is obsolete.
- **Ops caveat:** a `pnpm mock` left running from a previous session serves *old* code (tsx doesn't hot-reload) and holds port 8787 — found and killed one from 2026-07-24 during verification. If streaming misbehaves, check for a stale mock first.
- Lesson 0004 (`0004-the-response-becomes-a-process.html`) + lesson-map note + 4 terms at `introduced`: [[server-sent-events]], [[delta]], [[async-iterator]], [[message-stream]].
- **Recall debt:** the user reports completing lesson 0003 + exercises, but no learning record exists for lesson 0003's §7 say-it-in-your-own-words (incl. the [[sdk]] definitional check from learning-records/0005). Collect it in chat before or alongside lesson 0004's lab; record evidence, promote on demonstration only.
- Removed an accidental paste from the lesson-0003 map note (a terminal remark: user has **no API key, subscription only**) — consistent with the settled mock-first cost route; reconfirm the auth/billing route before any live-call exercise.
- Next lesson promised in 0004's footer: `04-validate-the-boundary` — Zod at the JSON boundary (the assertion→parse payoff set up since lesson 0001 §3), closing Phase 0.
- **`ROADMAP.md` created (user request):** all phases 0–6 with per-phase goals, exit criteria, and lesson tables. Firmness gradient by design — shipped = history, next lesson (0005) = firm, everything further = provisional/gated — so it does not violate the never-generate-a-course-in-advance rule. **Maintenance duty:** when a lesson ships, flip its status there (and resequence freely for unshipped rows); phase 2+ ids are assigned only when a phase opens.

## Update 2026-07-25 — governance: CLAUDE.md promoted to constitution; `wiki/course/` created (user request)
- **Trigger:** the user's course review found the material coherent and correctly scoped but missing its thematic spine and overall context — unclear what skills the course ends with and how they are used in Hermes OS; and lessons 0001–0004 needed post-hoc materials to be fully understood (`lessons_review.md` + `learning-records/supplement-signature-trace-from-new-anthropic-to-message.html`). Goal: make such supplements the rare exception by moving what they added into standing law.
- **CLAUDE.md is now the course constitution** (wins all conflicts, including with this file's Workspace conventions). Articles I–VII: I ships (the triple + lab + bookkeeping), II anatomy (mission callout must name the spine thread and integration-scenario step S1–S9), III explanation standards (wire truth, layer accounting, signature discipline, type+value pairing, collision tables, seen-instance rule, coinage deconfusion, new-vs-reprise + compression), IV evidence (version pinning elevated to law), V recall (the shipped quiz calibration pinned — user confirmed the level is right), VI sequence/scope, VII supplements-are-defect-signals (amendment procedure).
- **`wiki/course/` created** (index `COURSE.md`, frontmatter `type: course-doc`): [[course-spine]] (terminal skills table + the arc; normative), [[hermes-integration]] (why TypeScript/the SDKs are integral to Hermes OS; course-artifact ↔ OS-component map; the one-audit-job scenario S1–S9; normative), [[course-pedagogy]] (gap → Article defect record from the review/supplement), [[course-module-graph]] (ROADMAP as Mermaid graphs; sync duty on status flips). ROADMAP.md links across.
- Existing lessons deliberately **not** modified (user instruction) — Article VII makes that the standing rule: fix forward, retro-edit only on explicit request.

## Update 2026-07-27 — session 5 (lesson 0005 · lab exercise 04-validate-the-boundary · Phase 0 closes)
- **Mock server can now let its contract drift** (JSON path only; exercises 01–03 re-run as regression, unchanged): `x-mock-scenario: drift` header → 200 whose body has `usage.output_tokens` as the **string** `"42"` and `stop_reason: "end-turn"` (hyphen). Two drifts on purpose: a type-level lie (caught by `z.number()`) and a value-level lie (`"end-turn"` *is* a string — only `z.enum` catches it; the schema carries more contract than exercise 01's `stop_reason: string` interface ever did).
- **`04-validate-the-boundary` scaffolded**: `zod` pinned **exact 4.4.3** (no `^` — issue codes and `prettifyError` formatting are version-specific; Article IV). Part A ships complete (the motivating demo), Parts B/C are TODO; whole exercise typechecks shipped.
- **Zod behavior verified empirically** (installed `.d.ts` at `zod/v4/classic/` + live runs): drifted body through exercise 01's `as` pipeline → no error anywhere, ledger `11 + "42"` = `"1142"` (string concat), `> 1000` ceiling check fires a **phantom breach** (actual spend 53); same bytes through `safeParse` → `success: false` with **2 issues from one parse** (`invalid_value` at `stop_reason` with `values` list; `invalid_type` at `usage.output_tokens` with `expected: "number"` — v4 issue fields); `z.prettifyError` renders `✖ … → at path` lines; clean path → ledger 53, `typeof number`, and **unknown keys stripped** (wire 9 keys → 7; `usage` 4 → 2; default `z.object` policy, `strictObject` would reject — disclosed in the lesson).
- Lesson 0005 (`0005-validate-the-boundary.html`) + lesson-map note + 4 terms at `introduced`: [[json-boundary]], [[zod-schema]], [[safe-parse]], [[schema-inference]]. First lesson authored fully under the constitution: new-vs-reprise callout, five-sentence compression, "parse" collision table, syntax/meaning/runtime table for `z`, seen-instance (safeParse's union ← `block.type`/`event.type`).
- **Phase 0 complete** — ROADMAP and module graph flipped; Phase 1 open, 0006 The Model Gateway is ▶ (its entry decision — provider neutrality — still open, must land there).
- **Ops caveats hit again:** (1) a stale `pnpm mock` from earlier today held port 8787 serving pre-drift code — killed it (same trap as 2026-07-25; check first whenever the mock misbehaves). Background mock stopped after verification — no stale server left. (2) `pnpm -r typecheck` at the lab root currently **fails** on the user's own `02-model-client-sdk/src/cilent2.ts` (committed experiment file, syntax error at line 43) — deliberately not touched; per-exercise typechecks all pass. Flag to the user.
- **Recall debt outstanding (Article V.3):** say-it-in-your-own-words responses for **lesson 0003 §7** (incl. the [[sdk]] definitional check) *and* **lesson 0004 §8** are still uncollected — the user reports both lessons complete, but no learning records exist. Collect in chat before or alongside the 0005 lab. [[runtime-validation]] (introduced 0001) is the prime promotion candidate once used correctly in the 0005 work.

## Update 2026-07-27 — recall debt cleared (lessons 0003 §7 + 0004 §8, same day as session 5)
- The user delivered all eight say-it-in-your-own-words answers in chat; **all correct, mechanism-level** — full evidence in learning-records/0006 (lesson 0003) and 0007 (lesson 0004). The session-5 "recall debt outstanding" bullet above is resolved.
- **The [[sdk]] definitional gap (learning-records/0005) is closed with evidence**: under recall pressure the user produced the relational definition (library that does an API's chores; the wire protocol unchanged), not the stock one. The watch-pattern (dictionary definitions under pressure) did not reoccur — stop tracking it.
- **Promoted to `demonstrated` (10):** [[server-sent-events]], [[delta]], [[async-iterator]], [[message-stream]], [[request-options]], [[api-client]], [[retry-with-backoff]], [[cancellation]], [[stop-reason]], [[model-gateway]].
- **Held at `introduced`, with a promotion path:** [[runtime-validation]], [[discriminated-union]], [[narrowing]] → promote on the 0005 lab's Parts B/C (safeParse union narrowing = their cleanest workout); [[typed-error]], [[declaration-file]] → not exercised by these answers; pressure-test alongside the 0005 say-it or the 0006 gateway work.
- **Carry-forward for lesson 0009 (bounds):** the user derived unprompted that in-stream budget aborts must act on a *conservative estimate* because true `output_tokens` arrive only in `message_delta` — quote this back when designing S6 enforcement.
- Two sharpenings given in chat, worth not repeating as errors: the SDK performs **no** runtime shape validation of success bodies (not "not generally"); and timeouts are among the retried failures (measured session 3).

## Update 2026-07-29 — session 6 (lesson 0006 · lab exercise 05-model-gateway · Phase 1 opens)
- **`05-model-gateway` scaffolded** (five files, and the file boundaries are the lesson): `gateway.ts` — the port, Hermes-owned, given; `supervisor.ts` — policy, given, imports only the port; `anthropic-gateway.ts` — the adapter, happy path + boundary parse given, **error classification is TODO Part B**; `fake-gateway.ts` — **TODO Part C**; `main.ts` — wiring + parts driver (`pnpm job a|b|c`). Deps: `@anthropic-ai/sdk` ^0.113.0 (verified against 0.113.0), `zod` 4.4.3 exact. Whole exercise typechecks in the shipped state; parts B/C crash with instructive messages until implemented.
- **Gateway behavior verified empirically against the mock** (all numbers in the lesson are these runs): clean call → `{ outcome: 'landed', tokensSpent: 53, notes: ['stop: completed', 'request: req_mock_0001'] }` (wire `end_turn` → Hermes `completed`); 429 with `maxRetries: 0` → `{ kind: 'throttled', retryAfterMs: 5000 }` (wire `retry-after: 5` s → port ms); abort at 100 ms → `{ kind: 'aborted' }`; exercise 04's drift scenario through the adapter → `malformed_reply` with the same 2 issues, supervisor books **0** tokens (vs. exercise 04 Part A's `"1142"`); with the mock **stopped**, `FakeModelGateway` ran the same supervisor (incl. the retry-later policy branch) in **0.6 ms**.
- **Provider-neutrality decision LANDED (was open since session 1): provider-neutral port, exactly one live adapter.** Why: the port's vocabulary (`ModelCall`/`ModelReply`/`StopCause`/`GatewayFailure`) is derived from the loop's needs (S4–S6) and names nothing provider-shaped, so neutrality costs nothing; a second live adapter serves no requirement and no benchmark (MISSION's no-speculative-work rule); the fake is the second implementation that keeps the port honest; provider choice, when it comes, is routing policy above the port. Recorded in ROADMAP (Phase 1 entry decision), [[model-gateway]], and lesson 0006 §4.
- Lesson 0006 (`0006-the-model-gateway.html`) + lesson-map note + 4 terms at `introduced`: [[port]], [[adapter]], [[fake]], [[dependency-inversion]]. Second lesson authored fully under the constitution (layer-accounting table, port collision table, syntax/meaning/runtime table for the interface, fake-vs-mock table, new-vs-reprise, five-sentence compression). The learner's own 0008-record argument ("a plausible silent error is more dangerous than a conspicuous false alarm") is quoted in §3 as the rationale for validating `usage` at the boundary.
- **Promotion paths:** [[typed-error]] and [[declaration-file]] (held since 0003) are pressure-tested by lesson 0006 §8 Q2/Q3 — collect the say-it answers in chat before or alongside the 0007 lab, promote on evidence. The four new terms promote on demonstrated use in the Part B/C implementations or the say-it.
- **Ops caveat, third occurrence:** a stale `pnpm mock` from 2026-07-28 holds port 8787 (PID 96372, left over from the user's 0005 session; permission to kill it was declined this session, so it is **still running**). It happens to serve current code (mock-server.ts unchanged since 07-27), but the user should Ctrl+C/kill it before running the 0006 lab, or the lab's `pnpm mock` will die with EADDRINUSE. Lesson verification ran on a private instance (`PORT=8899` + `ANTHROPIC_BASE_URL`) that was stopped afterwards.
- Not touched, still flagged from session 5: `02-model-client-sdk/src/cilent2.ts` (user's experiment file) still breaks `pnpm -r typecheck` at the lab root; per-exercise typechecks pass.

## Update 2026-07-29 — supplement 0006a (Hermes Architecture Primer) + Article III.9 (user request, same day as session 6)

- **Why a supplement was needed:** lesson 0006 quotes S4's "above it: Hermes policy — routing, provider, model choice" and says "routing is policy" without first teaching the system those words live in — the Spec-to-Evidence Loop, the supervisor's future role, what operationally counts as Hermes policy, and which capabilities exist in exercise 05 versus which are only planned. A careful reader could mistake the one-call policy seed (`superviseOneCall`) for a routing engine, complete supervisor, budget/permission system, or durable trace. Per Article VII this is a defect signal — recorded as [[course-pedagogy]] row 12.
- **What ships:** `lessons/0006a-hermes-architecture-primer.html` (~20–30 min; one end-to-end Hermes run with every step labeled implemented/seeded/planned; the operational definition of policy vs its four neighbours — port contract, wiring, adaptation, SDK mechanics — plus the wire; `superviseOneCall` traced as a **policy seed**; wiring-vs-routing with the load-bearing sentence *"lesson 0006 reserves model selection for policy; it does not yet implement model-selection policy"*; three Mermaid diagrams — intended loop with the three graphs separate, layer/ownership stack, present-vs-future; who-decides matrix with the two-retries ambiguity resolved; two classification exercises, 4-question quiz, 4 say-it prompts, five-sentence compression). Durable compact form: `wiki/course/course-architecture.md` (`doc: architecture`, `normative: false` — a mirror; MISSION/ROADMAP/[[hermes-integration]] win conflicts). Three terms at `introduced`, lesson `"0006a"`: [[hermes-policy]], [[composition-root]] (alias *wiring*), [[routing-policy]].
- **Why a supplement, not lesson 0007:** it adds no capability, no lab, no new spine thread — it is context for material already shipped. Numbering it would displace the firm 0007 (TaskSpec) and violate feedback-first sequencing; `0006a` keeps 0007's number and status untouched.
- **Claims in lesson 0006 narrowed (retro-edit authorized by the user's request):** §4's "The fake is the second provider, for free" → "the second *implementation* … a test double, not a second provider, and not proof of interoperability with any real one." Also added: a callout after the mission callout linking the primer and stating when to read it (end of §1, or right after the lesson, before 0007). Exercise 05 README gained the same pointer plus an honest-scope paragraph; runtime behavior of the exercise is untouched.
- **Defect found while validating:** the shipped `supervisor.ts` header comment contained the literal string `"@anthropic-ai/sdk"` ("grep it and find nothing"), which made the README's own dependency-direction grep hit three files instead of the documented two. Reworded the comment (no code change, runtime untouched); `grep -rl "@anthropic-ai/sdk" src/` now hits exactly `anthropic-gateway.ts` and `main.ts` as documented.
- **Constitution amended (Article VII procedure):** new Article III.9 *Present-vs-planned labeling* — wider-system capabilities a lesson references must be labeled implemented/seeded/planned, planned ones cited to ROADMAP/MISSION and never written in present tense; architecture context links to [[course-architecture]] instead of being re-implied. ROADMAP Phase 1 gained one supplement line; no status or sequence changed — 0007 remains ▶.

## Update 2026-07-30 — supplement 0006b (The Hermes Control Plane: From Job to Evidence) + Article III.9 extended (user request, prompt.md)

- **Why a second supplement was needed:** 0006a closed row 12's *code-seam* gap but still assumed the surrounding Hermes OS was defined somewhere — the course said "job", "supervisor", "routing", "Spec-to-Evidence Loop" while the governance record that defines them (PDR-001 accepted 2026-07-05, ADR-0001..0021, roadmap, open decisions in the `hermes-os` repo, mirrored under `docs/hermes_os/`) was never surfaced. A learner could not answer *what is a Hermes job, what lifecycle does it follow, when does the Model Gateway become necessary* — nor see the decisive fact that the real Wave-1 audit skeleton reached human review with **zero model calls**. Per Article VII: defect signal, recorded as [[course-pedagogy]] row 13.
- **What ships:** `lessons/0006b-the-hermes-control-plane.html` (~35–50 min, deliberately zero TypeScript; begins with the actual v1 job `hermes rag audit atlas --graph-health --cost-report --no-writeback` and walks it in twelve moments; defines the OS and its v1 boundary, the Hermes job — eight-field Job Envelope, Context Pack, composed job structure — the fourteen control-plane components with an ownership table, eight policy families, a **proposed** job state machine grounded only in accepted transition facts, the Spec-to-Evidence Loop with ten evidence categories, capability routing before model routing, the six-gateway map, the Model Gateway placement rule and its twelve must-nots; five Mermaid diagrams incl. a stateDiagram; four classification exercises, six-question quiz per the user's spec — a deliberate, prompt-directed extension of Article V's four-question calibration, format otherwise unchanged — five say-it prompts, seven-sentence compression). Nine terms at `introduced`, lesson `"0006b"`: [[hermes-job]], [[job-envelope]], [[context-pack]], [[job-supervisor]], [[capability-routing]], [[capability-gateway]], [[spec-to-evidence-loop]], [[drift]], [[artifact-vault]]. Lesson map: [[lesson-0006b-the-hermes-control-plane]].
- **Durable architecture reference created (per prompt §4B):** canonical at `C:\Code\Hermes OS\docs\architecture\hermes-job-control-plane.md` (the governance repo), mirrored to `docs/hermes_os/architecture/hermes-job-control-plane.md` here (same convention as the five root-doc mirrors; re-copy on change). It is labeled a reference with proposed clarifications — PDR/ADRs win all conflicts.
- **Status discipline:** all claims graded **accepted / scaffolded / planned / proposed clarification / open decision / illustrative only** against the governance record; 0006a's implemented/seeded/planned continues to grade lab code only. Article III.9 amended accordingly (Article VII procedure).
- **Contradictions found and recorded, not resolved:** (1) ADR-0001 "typed job manifest" vs ADR-0006/0007/0012 "Job Envelope" — terminology split; (2) the course's **TaskSpec** (lesson 0007) has no governance counterpart; (3) ADR-0018 is titled a task-state policy but enumerates no states — the lesson's lifecycle is a proposed clarification. All three filed as routed items in the governance repo's `docs/open-decisions.md` (2026-07-30 rows) rather than settled silently. Also honored: ADR-0021's required wording — the Neo4j read-only projection is "config-soft, check-verified", never "enforced".
- **Integration:** pointer callouts added to lesson 0006 (extends the 0006a callout with the reading order 0006 §1 → 0006b → 0006a → rest) and 0006a (new callout before the version pin); lesson-0006 map note gained a 0006b blockquote; ROADMAP Phase 1 gained a second supplement line; module-graph note links the map; course-architecture.md gained the "two views, two records" note; exercise 05 README gained one sentence. No status or sequence changed — **0007 remains ▶**; no runtime code touched anywhere.
- **Defect found while validating (same procedure as 0006a's grep fix):** lesson 0006's shipped sequence diagram never rendered — headless-browser verification (Edge, vendored mermaid 11.16.0) showed a "Syntax error" bomb where the diagram should be. Root cause: a **semicolon inside the `Note over` text** ("No exception crossed; the supervisor…") — mermaid's lexer treats `;` as a statement separator even inside note text, so the remainder parsed as a new actor expecting an arrow (confirmed with `mermaid.parse`: *Expecting SOLID_ARROW…, got NEWLINE*). Fixed by replacing the semicolon with an em dash in `lessons/0006-the-model-gateway.html` and the twin diagram in `wiki/lessons/lesson-0006-the-model-gateway.md`; 0006 now renders flowchart + sequence cleanly (3× repeat runs). House rule earned: **no semicolons in unquoted Mermaid text** (sequence messages/notes, state labels); quoted flowchart labels are safe. All five 0006b diagrams and 0006a's three verified clean the same way (5× repeat runs each).

## Update 2026-08-08 — readability regime (user request: the lessons are unreadable)

The user reported lesson 0006 was barely finishable and 0006a impossible, and asked for an
ASD-STE100-compliant style plus consideration of the `no-ai-slop` plugin. Measurement confirmed a
monotonic drift across all eight shipped lessons: mean sentence length 15.6 → 27.0 words, body 1,339 →
7,217 words, em-dashes 26 → 185, sentences over 35 words 5 → 44.

- **The root cause is this workspace's own procedure**, not carelessness. Article VII answered every
  confusion report by amending an Article, and all nine Article III standards *add* required content.
  None limited length, sentence complexity, or vocabulary, so a confusion report could only ever produce
  more apparatus. Full argument: `wiki/course/course-pedagogy.md` row 14.
- **`docs/style/ste-profile.md` is binding** via new Article VIII. It is **derived from** ASD-STE100
  Issue 9 (15 Jan 2025) and **not compliant** — the ~900-word approved dictionary is ASD copyright and
  cannot be vendored here, and it targets aircraft maintenance procedures. Never describe it as
  compliant. **Open action:** request the free official Issue 9 copy from `asd-ste100.org` and reconcile
  the profile against it; until then no rule cites an ASD rule number.
- **`wiki/terms/` is now the Technical Names registry** — ASD-STE100's own mechanism for domain
  vocabulary, mapped onto infrastructure that already existed. A word is legal only if it is ordinary
  English, a registered term defined at first use in ≤20 words, or a literal `<code>` identifier. This
  is the rule that answers the user's main complaint.
- **`no-ai-slop` (Peter Yang, MIT) is vendored, not installed** — the plugin installs globally and this
  needed project scope. Rules at `docs/style/vendor/no-ai-slop.md`. Its *preserve voice*, *minimum
  effective edit* and *cut proportionally* principles are **rejected** for lessons: they are written for
  personal essays, and the word budget is the whole point. Its pattern list, banned words and two-mode
  (detect, then edit) workflow are adopted whole.
- **Article III.8 conflict decided by the user, 2026-08-08:** `no-ai-slop` bans summary-recap
  conclusions; III.8 requires the closing compression. The compression stays, bounded to 5 sentences ×
  25 words with no undefined terms. Lesson 0006a's 178-word "compression" fails and will be rewritten.
- **Constitution amended:** new **Article VIII**; III.7 changed from *deconfuse coinages* to *do not
  coin*; III.8 bounded; III.9 labels confined to one table; II.4 given a 2,000-word number; and **VII
  amended so a repair may subtract** — the ratchet now turns both ways.
- **Enforcement surfaces:** `.claude/skills/lesson-authoring/` auto-loads the profile on any lesson task,
  so no manual setup is required; `.claude/output-styles/lesson-prose.md` is opt-in per session with
  `keep-coding-instructions: true`, so engineering behaviour is untouched; `tools/lesson-lint.mjs` is
  **not built yet** — until it exists, check the mechanical rules by hand and say so. Never claim a lint
  that did not run.
- **Rewrite authorised.** The user explicitly asked for the shipped lessons to be rewritten, which is
  Article VII's explicit-user-request exception to "shipped lessons are history". Agreed scope: all eight
  lessons; 0006b demoted to a reference page under `docs/hermes_os/architecture/`; 0006 + 0006a re-cut
  into short lessons rather than translated sentence by sentence. **Not started.**
- A worked before/after sample of 0006a §2 sits at `.scratch/lesson-clarity/sample-0006a-section2.html`.
  It predates the profile's final section 6 and has not been rechecked against it.

## Update 2026-08-08 — supplement 0006a rewritten, the first test of the regime

- **0006a: 4,088 words and 60 errors → 1,320 words and 0.** It passes `tools/lesson-lint.mjs`. Retitled
  *What Counts as Policy*, because that is the one question it answers. Filename unchanged.
- **The rewrite cut scope, it did not compress prose.** Under Article VIII the budget forced real losses,
  and they are itemised in the new map note `wiki/lessons/lesson-0006a-what-counts-as-policy.md`: the
  nine-moment narrative (kept there as Diagram 2), the file-by-file layer stack and both call
  walkthroughs (reprise of lesson 0006), the ownership matrix (restated the five-category table), and the
  argument for provider-neutral types (belongs with the port, in lesson 0006). Four opening callouts of
  ~380 words became a footer.
- **Three terms now have a `<dfn>` at first use**, which they never had: [[hermes-policy]],
  [[composition-root]], [[routing-policy]]. That was the TERM-1 finding.
- **Three linter bugs were found by using it, and fixed:** `<button>` was not a block boundary, so four
  quiz options read as one 45-word sentence; markdown tables were not split into cells, so a table read
  as one 107-word sentence; and *wiring*, *routing*, *streaming* were treated as participles although
  this course uses them as nouns. Every lesson's warning count moved as a result. **Only the third fix
  changed a rule rather than a parser bug** — worth remembering, because tuning a linter until your own
  text passes is the failure mode here.
- **Two genuine violations in my own drafts were fixed in the text, not the tool:** a gerund clause
  opener (SENT-5) and the banned coinage "the three graphs" (TERM-2) in the map note.
- **Known linter gaps, recorded rather than left to be discovered.** Quiz `data-why` feedback lives in an
  HTML attribute, so the linter never sees it — in the old 0006a that was roughly 800 words of unchecked
  reader-facing prose. PARA-7 anchors on the phrase "keep only N sentences", so moving that phrase into a
  heading would hide the compression from the check. Both need fixing before the remaining rewrites.
- **Still to rewrite:** 0001 to 0006 and 0006b. 0006b is 6,669 words and 85 errors, and the agreed plan
  demotes it to a reference page rather than rewriting it as a lesson.

## Update 2026-08-08 — lesson 0006 rewritten (second test of the regime)

- **0006: 3,860 words and 60 errors → 1,992 words and 0.** It passes `tools/lesson-lint.mjs`, as do its
  map note and all four of its term notes. Title and filename unchanged.
- **The cut was scope, not diction.** Losses are itemised in the map note under *What the 2026-08-08
  rewrite cut*: the two supplement callouts (355 words before the first teaching sentence, now three
  footer lines), the above/below explanation that supplement 0006a now owns, two rows of the
  mock-versus-fake table, one classification item, and one say-it question.
- **Four `<dfn>` definitions added**, which the lesson never had: port, adapter, fake, dependency
  inversion. Each is 20 words or fewer at first use, and none of the four definitions depends on an
  undefined term.
- **Em-dashes went from 114 to zero.** Every one of them marked a second idea, so each became a sentence.
  The 2,000-word budget is what made that affordable.
- **The judgment rules were judged, not measured, and the calls are recorded** in the session's detect
  pass: metadiscourse (*"B3 deserves a slow look"*), fake-profound endings (*"That ignorance is the
  product"*), synonym cycling across *seam / line / boundary / contract*, and PARA-6 status labels moved
  inline-to-one-table. SENT-3 passive voice is still not implemented in the linter, so I read for it.
- **The apparatus is the binding constraint, not the prose.** Article III's required tables (layer,
  collision, signature, status), the new-vs-reprise list and the bounded compression cost about 500
  words. The quiz and classification prose costs about 600. That leaves roughly 900 words for the four
  concept sections, and the lesson only fit after two rounds of trimming. Any future Article that adds
  required content to a lesson should state which of these it displaces.
- **The map note and the four term notes were rewritten too**, because `docs/style/ste-profile.md` governs
  `wiki/**/*.md` and all five failed it. The term notes' `status` and `introduced` dates are untouched.
- **The linter cannot quote a banned coinage, even to say it was removed.** The map note originally listed
  the four deleted phrases by name and failed TERM-2 for it. The list now cites the profile instead. Worth
  knowing before writing any other removal record.
- **Not verified this session:** the two Mermaid diagrams were not re-rendered in a browser. Their source
  changed only in punctuation, and both blocks are free of semicolons (the 2026-07-30 house rule).
- **Still to rewrite:** 0001 to 0005, and 0006b. 0006b remains slated for demotion to a reference page.
- **Stray file, untouched:** an untracked duplicate of the old lesson sits at the repo root
  (`0006-the-model-gateway.html`). It is now stale. Delete it when convenient.

## Update 2026-08-08 — lesson 0007 shipped, the first lesson authored under the regime

- **0007 *The TaskSpec Is a Contract* + lab `06-taskspec`.** 1,893 words, 0 errors, 0 warnings from
  `tools/lesson-lint.mjs`. Its map note and all three term notes pass too. This is the first lesson
  written to Article VIII rather than retrofitted to it, and the budget was not the binding constraint —
  it landed 107 words under without cutting scope.
- **The user's `help_for_claude.md` was the brief.** Read it before authoring. Three new Technical Names
  only (`task-spec`, `admissibility-check`, `schema-refinement`), each with a `<dfn>` of 20 words or
  fewer at first use, against a budget of six. Zero em-dashes in prose. No coinages.
- **What the lesson teaches:** a schema for the *work* rather than for bytes off a wire; the parse as a
  dispatch gate; `.default()` splitting one schema into `z.input` and `z.output` types; and a refinement
  as the rule no single field can carry.
- **Every number in the lesson is measured, not asserted** (Article IV.2), against zod 4.4.3 and SDK
  0.113.0. The valid file's 5 keys become 7 after defaults fill. The job lands at 65 tokens. One bad file
  yields 3 rejections from one parse. `over-ceiling.json` is refused by the refinement at path
  `maxTokens` with code `custom`.
- **The strongest measurement was found by probing, not by design.** "Costs zero tokens" is easy to
  assert. The evidence is two independent facts: `fake.calls.length === 0`, and the mock's request
  counter not advancing across a whole Part B (Part A takes `req_mock_0001`, the next Part A takes
  `req_mock_0002`). Worth reusing whenever a lesson claims something did not happen.
- **A measured Zod fact that surprised me and is now taught:** a refinement does not run when any field's
  type fails. A spec missing `owner` *and* breaking the ceiling rule reports the `owner` issue alone, so
  one bad file can be refused in two rounds. Verified with a throwaway probe against 4.4.3.
- **Three files were carried into `06-taskspec` from `05-model-gateway` unchanged** (`gateway.ts`,
  `anthropic-gateway.ts`, `fake-gateway.ts`). That is the lesson's own claim about layering, so it had to
  be literally true, and the layer table cites it.
- **The linter's sentence splitter needs a capital after a full stop.** Two false-looking failures were
  real: a sentence beginning `<code>allowedTools</code>` and a compression sentence beginning
  `<code>.default()</code>` each glued onto the previous sentence and blew the word limit. Start a
  sentence with an ordinary word when the next token is a lowercase identifier.
- **Markdown list items lint as one block.** Six two-sentence bullets in the map note read as a 10
  sentence paragraph and failed PARA-1. One sentence per bullet is the safe shape.
- **Pre-existing debt paid, not deferred:** `wiki/course/course-module-graph.md` failed the profile with
  5 em-dashes and an over-length sentence. The write hook caught it on a routine status flip. It now
  passes. The hook is doing what it was built for.
- **Judged rather than measured, and recorded as required by VIII.6:** SENT-3 (passive voice) is not
  implemented in the linter, so I read for it. SENT-2, PARA-2, PARA-4, PARA-6, BAN-6, BAN-10 to BAN-14
  and BAN-18 were judged by eye. PARA-6's one status table sits at the end of section 4.
- **No test framework exists in `hermes-sdk-lab`, so `/tdd` had no seam to work at.** Verification is
  `pnpm typecheck` plus live runs of all three parts against the exercise 01 mock, which is the lab's
  established form. Introducing a test runner would have been a scope change, so I did not.
- **The two-axis review caught one factual error the linter never could.** "Part B refuses three files"
  appeared in the layer table and in quiz Q2. Part B refuses **two** (the third file is Part C's). A
  graded question carried a false premise. Fixed. This is the argument for running `/code-review` even
  when the lint is clean: the linter grades prose, not truth.
- **Two more accuracy fixes from the same pass.** "Three files arrive from exercise 05 unchanged" was not
  literally true, because header comments changed and the adapter's TODO banner was removed. The claim is
  now "no code changed in `gateway.ts` or in either implementation", which is verifiable. The lab README
  said "four files" where its own table said three.
- **Article III.1 (wire truth) was genuinely missing and is now paid.** The lesson claimed the spec's
  `maxTokens` reaches the wire without showing the exchange. I captured the real request with a throwaway
  logging server in the scratchpad, and §2 now carries it: `"max_tokens":1024` from a file that names no
  `maxTokens`. Code blocks do not count against the word budget, so wire truth is nearly free. Worth
  remembering when a budget feels tight.
- **An unresolved rule conflict, flagged rather than silently broken.** TERM-3 reserves Article III.5's
  collision table for words an *external* system overloads. "Contract" is overloaded three ways inside
  this course (responsibility ④, the port, the TaskSpec), and the lesson's own title uses it. The
  collision table stands, and the honest alternative is renaming two of the three. **User decision
  needed.**
- **`seeded` is banned by TERM-6 and required by Article III.9.** The status table uses it, because the
  constitution wins. Recorded so the next amendment can settle it.
- **The lab's TODO convention is inherited and questionable.** `task-spec.ts` carries a `TODO (Part B)`
  banner directly above the finished implementation, exactly as `05-model-gateway/src/anthropic-gateway.ts`
  does. Both reviewers read 05 as leaving its TODO open; it does not. Either the solutions belong in a
  separate branch or file, or the labels should stop saying TODO. **User decision needed.**
- **Still to rewrite:** lessons 0001 to 0005, and 0006b. 0006b remains slated for demotion to a reference
  page.
- **Blocking the lab's recursive typecheck:** `hermes-sdk-lab/02-model-client-sdk/src/cilent2.ts`
  (misspelled filename) has a syntax error at line 43 and was committed in `359dcc9`. It fails
  `pnpm --recursive typecheck` for the whole workspace. All six other exercises pass individually. Left
  untouched, because it is the user's file.

## Update 2026-08-08 — two rule conflicts resolved (user decision)

Lesson 0007's session reported two places where the rules contradict each other, rather than silently
picking a side. Both were defects in the rules, not the lesson. The user chose to fix both.

- **The status label was a banned metaphor.** TERM-6 bans metaphors for mechanisms and names *seeded*
  as a failing example; Article III.9 required *seeded* as a label. The constitution wins conflicts, so
  0007 used it and flagged it. **The label is now `prepared`.** First attempt was `reserved`, rejected
  because lesson 0006a already uses "reserved" for the model choice, and TERM-3 forbids the second
  meaning. Renamed in CLAUDE.md III.9, the profile's PARA-6, lessons 0006/0006a/0007, `COURSE.md` and
  `course-architecture.md`. TERM-6 keeps *seeded* as a banned example and records why the label moved.
- **"Contract" was overloaded three ways by the course itself.** TERM-3 reserves Article III.5's
  collision table for words an *external* system overloads; a word the course overloads by itself must
  be renamed. 0007 kept the collision table and said so. **Now: *contract* names one thing, the
  TaskSpec.** Responsibility (4) is the *request and response shape*; `gateway.ts` is *the port*.
  0007's three-row collision table is gone, replaced by four sentences. TERM-3 records the ruling.
- `wiki/terms/request-contract.md` keeps its slug so `[[request-contract]]` links survive; its `term:`
  is now *Request and response shape*, with the old name as an alias. Rename the slug when 0001 is
  rewritten.
- **Pending:** lessons 0001 to 0005 and 0006b still carry the old wording for both words. They are due
  for rewrite anyway, so the renames ride along at no extra cost. 0007 says so in the text.
- Verified after the change: 0006, 0006a and 0007 still lint clean, as do both lesson-map notes.
  `request-contract.md` fails with 2 errors, which are pre-existing and identical at HEAD.
- Older dated entries above, and `course-pedagogy.md` row 13, keep the word *seeded* as written. They
  are records of what was decided at the time, not current instructions.

## Update 2026-08-08 — scenario steps must be glossed (user report)

The user read the lessons and could not tell what `S1`, `S4` and the rest referred to. They are the nine
steps of the worked job in `wiki/course/hermes-integration.md`. Article II.2 required a lesson to *name*
its step and never to *explain* it, so 22 bare codes shipped across five lessons.

- **New rule TERM-7:** each distinct step appears once as `S4 (model calls)`, six words or fewer; later
  mentions may be bare. Added to the profile and to Article II.2.
- **The linter checks it**, reading prose blocks rather than raw HTML. Lesson 0006 has Mermaid nodes
  named `S1` and `S2`; a raw-source check would have flagged those as scenario steps.
- **Glossed now:** 0006 (S1, S4, S6, S7), 0006a (S4), 0007 (S1, S8). All three still pass.
- **The budget bit back, as predicted.** 0006 sat at 1,992 of 2,000 words with four glosses to add, so
  its mission callout was tightened by the words the glosses cost. It now sits at 1,995. Per amended
  Article VII the new rule records what it displaces.
- **Pending:** 0005 and 0006b hold the remaining bare codes and will gloss them when rewritten.

## Update 2026-08-11 — lesson 0008 shipped, and the shared mock learned tool use

Lesson 0008 (*Tool Use, the Loop's Heartbeat*) and lab `07-tool-loop` are in. 1,680 words, 0 errors,
6 warnings from `tools/lesson-lint.mjs`. Three new Technical Names (`tool_use`, `tool_result`, `tool
loop`) against a budget of six, zero em-dashes, two diagrams.

- **The mock server grew a tool branch, and that was the right place for it.** `01-raw-http/src/mock-server.ts`
  is shared by every exercise, and it already grew once per lesson (streaming in 03, drift in 04). The
  change is additive: no `tools` key means the old code path, byte for byte. Verified by re-running
  exercises 04 and 06 against it — 06 still reports 65 tokens and the same three rejections.
- **The mock cannot reason, so it always asks for the first declared tool** and invents arguments from
  that tool's own JSON Schema. Article IV.3 disclosure is in the lesson footer and the lab README.
- **Wire truth cost one throwaway proxy again.** A logging proxy on 8788 in front of the mock captured
  both requests of one iteration. The measurement that came out of it is the lesson's best number:
  `input_tokens` 23 on request 1, **110** on request 2, for the same job. That is what statelessness
  costs, and asserting it would have been weaker than showing it.
- **`z.toJSONSchema()` removed a whole section I had planned.** A tool needs two descriptions of its
  input: JSON Schema for the model, and a runtime check for Hermes. Zod 4.4.3 derives the first from the
  second, so the lab declares one schema per tool. That is lesson 0005's single-source-of-truth move at a
  third boundary, and it saved explaining why two copies were allowed to drift.
- **I broke the TODO convention deliberately.** 0007's session flagged `TODO (Part B)` banners sitting
  above finished code as confusing, and asked for a decision. No decision was recorded, so 0008 ships no
  TODO banner at all: the code is complete, and the exercise is five run-observe-modify steps in the
  README. If you prefer the old shape, say so and I will restore it.
- **The honest half of `allowedTools`.** The spec decides which tools are declared, so an unlisted tool
  never reaches the model. That is not enforcement, because the reply is model output and can name
  anything. `runTool` checks the name again, and Part B measures the refusal travelling back as a
  `tool_result` with `is_error` set. The approval gate is still lesson 0010's, and the status table says so.
- **Judged rather than measured, as Article VIII.6 requires:** SENT-3 (passive voice) is not implemented,
  so I read for it. SENT-2, PARA-2, PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to
  BAN-14 and BAN-18 were judged by eye. The six remaining SENT-5 warnings are all classification-exercise
  labels (*Choosing which tool to ask for…*). They are noun phrases naming a step, not clauses opening
  with a participle, so I kept them.
- **Pre-existing debt paid, not deferred:** `wiki/course/course-module-graph.md` failed TERM-7 with seven
  bare scenario codes on one line. It is now a table with a gloss per step, and it passes.
- **`pnpm --recursive typecheck` is still blocked** by `02-model-client-sdk/src/cilent2.ts` (misspelled
  filename, syntax error, committed in `359dcc9`). Exercise 07 typechecks on its own, as do 01 and 06.
  Still your file, still untouched.

### What the two-axis review caught, and what I did about it

The review ran before the commit and found five factual errors in shipped-quality prose. The linter
grades style, not truth, so this is the second lesson running where `/code-review` was the only thing
that could have caught them. All five are fixed.

- **An exercise step with no failure to read.** Step 6 tells you to delete the line that pushes the
  model's turn, then read the failure. There was none: the mock validated only the first message's role,
  so a `tool_result` answering nothing returned 200. The real API rejects that. The mock now enforces the
  pairing rule, and the step produces `request rejected (400): … tool_result "toolu_…" answers no
  tool_use in the preceding message`. That is a better step than the one I wrote.
- **An id nobody would ever see.** Both wire blocks quoted `toolu_mock_0004`, because I captured them
  through a proxy after four earlier requests. A fresh mock hands out `toolu_mock_0001`. Recaptured, and
  the README now says to restart the mock before comparing ids.
- **Cost attributed to the wrong thing.** I wrote that each call resends the transcript *and the tools
  array*, then offered 23 → 110 input tokens as the measurement. The mock estimates from `messages`
  alone, so that rise is the transcript only. Both facts are true and only one is measured, so the
  lesson now says which is which.
- **Two comments that contradicted the code.** `fake-gateway.ts` claimed "no change to its code" while
  carrying a new line, and `anthropic-gateway.ts` claimed no domain file *contains* the wire's strings
  when several comments do. Now: one line added and why, and no line of domain *code* says them.
- **"Iteration" meant two things.** Part A was "one iteration end to end" and reported `iterations: 2`.
  The report field is now `modelCalls`, the constant is `MAX_MODEL_CALLS`, and an iteration is one tool
  call answered. TERM-3 applies to code as much as to prose.

Three requested changes I declined, with reasons, so the next reviewer does not re-raise them:

- **`MAX_MODEL_CALLS` as scope creep into 0009.** A loop with no termination is not shippable. 0009 still
  owns budgets, deadlines and the `AbortController`. The constant's comment now says it exists to make
  the code correct rather than to teach budgeting.
- **Duplicate ④ in the mock.** That file already marks the request contract, `stream` and drift as ④,
  because they are all responsibility ④.
- **The classification exercise's gerund labels** (*Choosing which tool to ask for…*). They are the six
  remaining SENT-5 warnings. They name a step; they do not open a clause with a participle.

Two smells were worth fixing on their own merits. The Zod issue formatter had reached three copies, so
it moved to `issues.ts` and all three boundaries import it. And `defineTool` now closes over each tool's
own schema, so a tool body reads `input.graph` instead of coercing an unknown, with no type assertion
anywhere in the file.

## Update 2026-08-11 — lesson 0005 rewritten to the profile

The 2026-08-08 readability rewrite reached lesson 0005. It went from 2,917 words, 37 errors and 17
warnings to **1,997 words, 0 errors and 2 warnings**. Its four term notes and its lesson-map note were
rewritten with it, and all five now pass. Scope was not cut: the lesson still teaches the same five new
ideas and keeps both diagrams, the wire capture, the layer table, the signature table and the "parse"
collision table.

- **Where the 920 words went.** Metadiscourse first (*Account for the layers before reaching for the
  fix*, *Three measured facts to sit with*, *One overloaded word to pin down before it bites*), then
  reasons repeated below the table that already stated them, then the exercise arc restating the lab
  README. Nothing measured was dropped.
- **91 em-dashes to 0.** The limit is 2. Every one marked a second idea, so each became a sentence or a
  comma. The same pass removed 9 clause-joining semicolons.
- **The two renames of 2026-08-08 rode along, as planned.** *Contract* now names only the TaskSpec:
  responsibility ④ is the request and response shape, and the drifted wire block says "the API allows
  four words" rather than "the contract says". No status label needed renaming, because 0005 had no
  status table at all.
- **Article III.9 was unpaid here and is now paid.** The lesson referenced S1, S2 and Phase 1 capability
  with no labels anywhere. There is now one table of six rows near the end, three implemented and three
  planned, per PARA-6.
- **TERM-7 glosses added:** `S1 (the envelope is parsed)` and `S2 (evidence is checked)`. That clears two
  of the bare codes the 2026-08-08 note listed as pending. 0006b holds the rest.
- **One factual error found while rewriting, not by the linter.** The old §3 code block said the
  `ZodSafeParseResult` union was "10 lines" in `parse.d.cts`. It spans lines 3 to 13, and the block shows
  each member folded onto one line. The comment now says so.
- **A linter behaviour worth knowing before the next rewrite.** The sentence splitter needs a capital
  after a full stop, so a sentence opening with `z.infer`, `parse` or `[[a-wiki-link]]` merges into the
  one before it and reads as a single over-long sentence. Four SENT-1 errors were this, not real length.
  Start such sentences with an ordinary word.
- **Judged rather than measured, as Article VIII.6 requires:** SENT-3 (passive voice) is not implemented,
  so I read for it. SENT-2, PARA-2, PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to
  BAN-14 and BAN-18 were judged by eye. The two remaining SENT-6 warnings are *the two cannot drift
  apart* and *the check and the type cannot drift apart*, which are verb phrases rather than noun
  clusters, so I kept them.
- **Not touched:** the lab `04-validate-the-boundary` and its README. No lesson claim about them changed,
  and every number in the lesson still matches the README's measured table.
- **Still to rewrite:** lessons 0001 to 0004, and 0006b, which remains slated for demotion to a reference
  page.

## Update 2026-08-12 — lesson 0006's judgment pass, and the renames it had missed

The 2026-08-08 rewrite left 0006 mechanically clean. A detect pass over the rules the linter cannot
decide found 14 defects in the HTML, and the linter found 9 errors in the cluster the rewrite never
revisited. All are now fixed. The lesson holds at 1,993 words, and its map note and four term notes pass.

- **The renames of 2026-08-08 never reached 0006.** The pending list named lessons 0001 to 0005 and
  0006b, so 0006 looked done. It still called the port a *contract* in four places, and `fake.md` in two
  more. *Contract* now names the TaskSpec alone here too. Responsibility ④ reads *the request shape*.
  Check a lesson's whole cluster after a rename, not the file the lint command names.
- **Three banned metaphors survived a rewrite that was looking for them.** *One seam fixes all three*,
  *the supervisor's kill switch*, and *a bug must stay loud*. The fourth was *the network cannot see
  build-time architecture*, which TERM-6 quotes almost verbatim as a failing example. The lesson now says
  TypeScript erases the port before the adapter builds the request.
- **The circled numbers were unreadable, and the user chose to pay for a key.** `①–⑥` and `②③④` are
  lessons 0002 and 0003's notation, glossed nowhere in 0006. The layer table's first row now names all
  six, and the `⑤` feedback reads *errors*. TERM-7 exists for bare `S4`; the same defect in a different
  notation is not checked.
- **The budget paid for it, as amended Article VII requires.** The key and the four rewritten sentences
  cost about 16 words. Two deletions covered them: *read it as a supervisor would*, and *It changes less
  than that claim suggests, so read the layers first*. Both were reader guidance under BAN-13.
- **`wiki/terms/model-gateway.md` is still broken and is out of scope.** 3 errors and 2 warnings: two
  sentences of 39 and 38 words, 3 em-dashes, 2 clause-joining semicolons, *property of the seam*, and
  *keeps the contract honest*. It carries `lesson: "0001"`, so the 0006 rewrite never touched it, but
  most of its body is about 0006. It needs a rewrite when 0001 does.
- **The per-edit lint hook reports intermediate states.** Fixing two errors in one file with two Edit
  calls makes the first call fail loudly. Re-run the linter before believing it.
- **Judged rather than measured, per Article VIII.6:** SENT-3 is not implemented, so I read for passive
  voice. SENT-2, PARA-2, PARA-4, PARA-5, PARA-6, TERM-1, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14
  and BAN-18 were judged by eye. Two calls went the other way and are recorded here. The classification
  items keep the passive, because naming the actor answers the exercise. *The line*, *the port* and *the
  boundary parse* stay, because the lede asks where the line goes and section 2 answers with the port.
- **Two defects surfaced during the edit pass, not the detect pass**, both in `fake.md`: *altitude* for
  the layer, and *policy tests shed the network*. Fixed under TERM-6 rather than deferred.
- **Not touched:** the lab `05-model-gateway`, `ROADMAP.md` and `course-module-graph.md`. No status
  changed and no lesson claim about the lab changed.

### The eight notes lesson 0006 links, rewritten the same day (user request)

The four term notes of a lesson are not the whole reading path. Lesson 0006's cluster links eight more
notes through its `**Related:**` lines, and seven of them failed the profile. All eight pass now:
`model-gateway`, `base-url`, `type-erasure`, `typed-error`, `sdk`, `test-double`, `cancellation`, and
`safe-parse`, which lesson 0005's rewrite had already fixed. 16 errors and 7 warnings to 0 and 1.

- **`model-gateway.md` was the worst note in the registry and the most read.** 39-word and 38-word
  sentences, 3 em-dashes, 2 clause-joining semicolons, *property of the seam*, and *keeps the contract
  honest*. It carries `lesson: "0001"`, which is why three passes over lesson 0006 skipped it while most
  of its body described lesson 0006.
- **Five more banned metaphors, all in notes written before the profile existed:** *the same seam* and *a
  deliberately designed seam* in `base-url`, *an SDK you can't see through is magic* twice in `sdk`, *the
  ancestor of* and *one altitude up* in `test-double`, and *the transport tears the request down* with
  *the SDK plumbs it* in `cancellation`. Each is now a statement of what the code does.
- **The rename reached four more notes.** *Contract* is gone from `test-double` and `base-url` as a name
  for an interface. `test-double` now links `[[request-contract|request and response shape]]`, which
  keeps the slug alive and shows the new name.
- **TERM-7 in a term note, not just a lesson.** `cancellation.md` now reads `S6 (budget limits)`, and
  `⑥` is glossed as cancellation where the note cites it.
- **One warning kept on purpose.** `cancellation.md` opens with *Stopping an in-flight request on
  purpose*. SENT-5 bans a participle that opens a clause. This is a noun phrase defining a noun, which
  is the house form for every definition line in `wiki/terms/`. Changing it would change 56 notes.
- **Frontmatter untouched in all eight.** No `status`, `introduced` or `demonstrated` date moved. This
  was a prose rewrite, and Article V.2 governs promotion.
- **Where the next hop stops, and why it should wait.** Those eight notes link 13 more that still fail,
  23 errors between them: `api`, `messages-api`, `api-key-authentication`, `api-version-header`,
  `request-contract`, `error-boundary`, `retry-with-backoff`, `request-options`, `declaration-file`,
  `narrowing`, `discriminated-union`, `runtime-validation` and `stop-reason`. They belong to lessons 0001
  to 0004, which are themselves unrewritten. `request-contract.md` is the clearest case: the 2026-08-08
  entry schedules its slug rename for when lesson 0001 is rewritten. Rewriting these notes first would
  put them out of step with the lessons that introduce them.

## Update 2026-08-15 — lesson 0009 shipped: the loop gets its bounds, and the gateway streams

Lesson 0009 (*Bounds and Termination*) continues lab `07-tool-loop` with Parts D–F. 1,974 words, 0
errors, 6 warnings from `tools/lesson-lint.mjs`; the map note and both term notes pass with 0/0. Two new
Technical Names against a budget of six: `termination` and `partial-artifact`. Zero em-dashes in prose,
two diagrams, both render-verified in headless Edge against the vendored mermaid.

- **The design decision of the session: the gateway now streams every call.** A bound checked only after
  a reply lands cannot stop the reply, and S6's "abort mid-generation" is unachievable on the JSON path.
  The adapter moved from `messages.create` to `messages.stream` + `finalMessage()`; the boundary parse
  runs on the assembled Message unchanged. `requestId` now comes from `stream.request_id` (the 0004
  finding that `finalMessage()` carries no `_request_id` paid off here).
- **The mock's streaming path learned tool use** — the same decision as its JSON tool branch, delivered
  as SSE with real grammar (`content_block_start` type `tool_use`, then `input_json_delta` chunks). The
  change is additive: no-tools streams are frame-identical to before. Regressions re-run: exercise 03
  (all parts, incl. the 41/164-char abort), 04 (drift), 06 (65 tokens), and 07 Parts A–C (217/95/65).
  The pairing-rule 400 fires before the stream branch, so 0008's exercise step 6 still works.
- **Every bound now comes from the spec.** `MAX_MODEL_CALLS` is gone; `maxModelCalls` (default 4) and
  `deadlineMs` (default 60000) joined the schema, both defaulting so a silent spec still terminates.
  `costCeilingTokens`, declared in 0007, is enforced at three moments: before a call (refuse to start),
  during (abort on estimate), after (book truth). Outcomes gained `over_budget` and `out_of_time`.
- **The user's 2026-07-27 carry-forward became the lesson's spine.** They derived after lesson 0004 that
  in-stream budget aborts must act on a conservative estimate because true `output_tokens` arrive only
  in `message_delta`. The mission callout quotes the prediction back; the wire section proves it with
  captured frames (`message_start` carries `input_tokens: 110` truth, `message_delta` carries
  `output_tokens: 42`, an aborted call receives neither). Estimator: one token per three chars, erring
  high on purpose.
- **Measured, not asserted:** Part D's fake was scripted for 3 asking replies and answered 2; Part E
  aborted at 46/82 chars and booked 191 estimated tokens against a ceiling of 190 (the honest overshoot
  is taught, not hidden); Part F's 2400 ms deadline landed at ~2424 ms with 24 chars kept. The port
  gained `CallProgress` (a third `kind`-discriminated union) and `partialText` on the aborted arm.
- **One `AbortController` per job serves every bound**; `AbortSignal.any` merges it with the operator's
  signal. The supervisor tracks `boundHit` because the abort itself cannot say why it fired — quiz Q3.
- **Recall debt from TWO lessons paid.** The user's say-it answers for lessons 0007 (record 0010) and
  0008 (record 0011) sat uncollected-into-evaluations; both sets are correct at mechanism level, and the
  0007 answer on refinement placement literally predicted this lesson's enforcement design. Evaluations
  appended to both records; **promoted to `demonstrated` (6):** [[task-spec]], [[admissibility-check]],
  [[schema-refinement]], [[tool-use-block]], [[tool-result-block]], [[tool-loop]].
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The six
  SENT-5 warnings are classification labels (*Refusing to start a call…*) — noun phrases naming a
  check, the same kept pattern as 0008's.
- **Ops notes:** verification ran on a private mock (`PORT=8899`) plus a logging proxy on 8898; both
  stopped afterwards, nothing holds 8787. A first proxy draft died on Node 22's `req.on("close")`
  firing at body-end — teeing SSE needs `res.on("close")` + `writableFinished`. The per-edit lint hook
  again reported intermediate states mid-fix; the fresh linter run is the truth.
- Still your file, still untouched: `02-model-client-sdk/src/cilent2.ts` keeps `pnpm -r typecheck` red.
- Bookkeeping: ROADMAP row 0009 ✅ with the streaming win named, 0010 flipped to ▶; module graph synced
  (phase banner, Phase 1 detail, artifact graph, S6 row).

## Update 2026-08-16 — lesson 0004 rewritten to the profile

The 2026-08-08 readability rewrite reached lesson 0004. It went from 1,881 words, 21 errors and 12
warnings to **1,994 words, 0 errors and 1 warning**. Its lesson-map note and all four term notes
([[server-sent-events]], [[delta]], [[async-iterator]], [[message-stream]]) were rewritten with it and
pass 0/0. Scope was not cut: both diagrams, the wire capture, the event table, all measurements and the
full quiz/classification apparatus survive.

- **The deletions paid for missing apparatus.** 64 em-dashes → 0, all bold-led bullets, the reader
  guidance ("Three things to sit with", "Spoiler shape") and the fake-profound lines ("the whole game of
  SDK literacy", "That conversation is the course") were removed. They funded four `<dfn>` definitions
  (TERM-1 — the lesson had none), a new-vs-reprise callout and bounded compression (III.8 — both were
  missing), a status table (III.9), a layer table, and a **version pin (IV.1 — the lesson had never had
  one; pinned to SDK 0.113.0 with the mock's synthetic pacing disclosed per IV.3)**.
- **Coinages removed:** *order of knowledge*, *the fold* (five uses, incl. two term notes), and
  *skeleton* as a reused quasi-term. All are now ordinary words: assemble, "what the server knows before
  generating". (NOTES.md is ungoverned, so they can be named here; the map note cites the profile
  instead.)
- **The 2026-08-08 renames rode along, as scheduled.** "Streaming changes delivery, not the contract" is
  now "Streaming changes delivery. The response shape does not change." — in the lesson and the map note.
  The `.d.ts` files are "the authoritative description", not "the real contract".
- **Circled numbers and scenario steps are glossed.** S6 (budget enforcement) in the mission callout per
  TERM-7; the new §2 layer table doubles as the ①–⑥ key (the 2026-08-12 decision); ⑥ reads
  "responsibility ⑥ (cancellation)" at each teaching use.
- **The status table tells today's truth, not ship-date truth.** Budget enforcement on the mid-stream
  abort is labeled **implemented — lesson 0009's lab, `07-tool-loop`**, not "planned": it runs now, and
  III.9 forbids present-tense claims only for capabilities that do not. Tool-use stream events likewise
  cite the mock since lesson 0009. The footer's "events the mock doesn't simulate yet" list shrank to
  `thinking_delta` for the same reason.
- **A new "stream" collision table (III.5).** The SDK overloads the word four ways (`stream: true`, the
  `Stream` return type, the `.stream()` method, `MessageStream`); the old lesson explained this in prose
  asides.
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The one kept
  warning is SENT-6 on *"output cost arrive last"*, a verb phrase, not a noun cluster.
- **Diagrams: text-only edits, not re-rendered.** Both keep the shipped structure; wording changed to
  drop em-dashes and drama. Both blocks are semicolon-free per the 2026-07-30 house rule. Render-verify
  alongside the next headless-browser session if wanted.
- **Not touched:** lab `03-streaming-and-cancellation` and its README (every number in the lesson still
  matches the measured runs recorded 2026-07-25), `ROADMAP.md`, `course-module-graph.md` (no status
  changed), and all term-note frontmatter (`status: demonstrated` dates preserved).
- **Related notes that still fail wait for their own lessons, per the 2026-08-12 ruling:** the rewritten
  cluster links [[stop-reason]], [[discriminated-union]], [[narrowing]], [[request-options]],
  [[messages-api]], [[endpoint]] and [[api-client]], which belong to lessons 0001–0003.
- **Still to rewrite:** lessons 0001, 0002, 0003, and 0006b, which remains slated for demotion to a
  reference page.

## Update 2026-08-16 — lesson 0001 rewritten to the profile; its 17-term registry resolved to 6

The 2026-08-08 readability rewrite reached lesson 0001. It went from 1,607 words and 21 errors to
**1,775 words, 0 errors and 1 warning** (a SENT-6 false positive — *header pins one revision* is a verb
phrase — judged and kept). The whole touched cluster of 21 files lints at 0 errors.

- **Scope was kept, and the constitution's missing apparatus was added, not just slop removed.** The
  lesson had predated Articles II–V: it gained a mission callout naming both threads and `S4 (model
  calls)` (II.2), a `messages`/`Message` collision table (III.5), a runtime value beside the `Message`
  interface (III.4), the signature-vs-implementation distinction (III.3), a new-vs-reprise callout and a
  bounded four-sentence compression (III.8), one status table (III.9/PARA-6), a fourth quiz question
  (the Article V calibration), and a version pin (IV.1). The `StopReason` union in §3 was re-verified
  against the installed 0.113.0 `.d.ts` this session.
- **The 2026-08-08 renames rode along as scheduled.** *Contract* is gone: responsibility ④ reads
  *request and response shape* everywhere, including the six-responsibility key the lesson introduces.
  `wiki/terms/request-contract.md` was renamed (git mv) to `request-and-response-shape.md`; inbound
  links updated in `test-double.md`, `json-boundary.md`, the lesson-0003 map, and the rewritten cluster
  notes. NOTES.md history keeps the old name, as records.
- **The 17-term registry was the structural defect, and it is resolved to six:** [[api]], [[sdk]],
  [[request-and-response-shape]], [[type-assertion]], [[type-erasure]], [[runtime-validation]] — each
  now has a `<dfn>` of 20 words or fewer at first use, which none had. Eleven notes moved to the lessons
  that exercise them, statuses and dates untouched: 0002 took `endpoint`, `api-key-authentication`,
  `messages-api`, `stop-reason` (now 9 registered); 0003 took `api-version-header`, `error-boundary`,
  `retry-with-backoff`, `cancellation`, `narrowing` (now 9); 0005 took `discriminated-union` (5, still
  0 errors); 0006 took `model-gateway` (5) and gained a `<dfn>` for it in the mission callout, paid for
  by tightening the same callout — 0006 now sits at 1,997 words, still 0 errors.
- **Deliberate debt, loudly:** lessons 0002 (19 → 23 errors) and 0003 (19 → 24) now carry BUDGET-terms
  9 > 6 plus TERM-1 for the arrivals. Both are next in the rewrite queue and cannot pass without a
  **user decision on demotion to ordinary English**. Candidates: `endpoint`, `api-key-authentication`,
  `api-version-header`, `error-boundary`, `narrowing` (ordinary vocabulary for a competent TS reader)
  and `messages-api` (a proper noun). Demoting them brings both lessons under the budget. Demotion is a
  registry question only — no note need be deleted, and `demonstrated` history is untouched either way.
- **Found mid-session: a lesson 0004 rewrite sits uncommitted in the working tree** (1,994 words, 0
  errors, four `<dfn>`s) with its map note and four term notes — from another session, not this one, and
  deliberately untouched here. It changed the term moves: `cancellation`, `stop-reason` and `narrowing`
  wanted 0004 homes, but the rewritten 0004 uses all three in prose without `<dfn>`s, so parking them
  there would have broken a clean lesson. They went to 0002/0003 instead; the 0002/0003 rewrites may
  re-home them if better.
- **`model-gateway.md` no longer lies about its lesson.** `lesson: "0001"` → `"0006"`, `phase: 1`, and
  the stale "named as the destination in lesson 0001" paragraph is gone. This closes the 2026-08-12
  note's "it needs a rewrite when 0001 does".
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Kicker
  states ~20 min honestly (no lab; the II.1 45–60 min template describes lab lessons).
- **Not verified this session:** the two Mermaid diagrams were not re-rendered in a browser. Their
  source changed in note and label text only, inside constructs that rendered before, and both blocks
  are free of semicolons (the 2026-07-30 house rule). Same disclosure as the 0006 rewrite.
- Pre-existing and untouched: the lesson-0003 map note's 2 errors (identical at HEAD); the
  `cilent2.ts` typecheck blocker.
- **Still to rewrite:** 0002, 0003 (both gated on the demotion decision above), and 0006b, which
  remains slated for demotion to a reference page.

## Update 2026-08-17 — lesson 0002 rewritten to the profile; four terms demoted (user decision)

The 2026-08-08 readability rewrite reached lesson 0002. It went from 1,613 words, 23 errors and 12
warnings to **1,744 words, 0 errors and 0 warnings**. The whole eleven-file cluster (lesson, map note,
nine term notes) lints at 0 errors. Scope was kept: the gates diagram, the six-break table, the
classification exercise and the whole quiz apparatus survive.

- **The gating decision landed.** The user chose the recommended demotion: [[endpoint]],
  [[api-key-authentication]], [[messages-api]] and [[stop-reason]] are ordinary vocabulary now. Each
  note keeps its body, status and dates, carries `lesson: ""`, and states the demotion with the date.
  Lesson 0002 keeps five Technical Names against the budget of six: [[test-double]], [[base-url]],
  [[lockfile]], [[es-modules]], [[strict-mode]] — each now has a `<dfn>` of 20 words or fewer, which
  none had. **Side effect, accepted:** GLOSSARY.md's *Awaiting promotion* DataView still lists the
  three `introduced` demoted notes, with an empty lesson column. Say so if it bothers the graph views.
- **A factual error found by the detect pass, not the linter:** the lede and §3 said "break it five
  ways" while the table has six rows and step 5 said "those six failures". Everything says six now.
- **The missing constitutional apparatus was added, not just slop removed:** a mission callout naming
  the six-responsibilities thread and `S4 (model calls)` (II.2/TERM-7); a one-sentence ①–⑥ key at
  first use (the 2026-08-12 ruling); **wire truth** — two captured exchanges (the full 200 and the 401
  envelope) recorded against a private mock on `PORT=8899`, stopped afterwards (III.1); a
  new-vs-reprise callout and a bounded four-sentence compression (III.8); one status table telling
  today's truth — exercises 02, 04 and 05 are implemented, not future (III.9/PARA-6); a fourth quiz
  question, on the mock's ~400 ms delay (Article V calibration); and a footer pin — typescript 5.9.3,
  tsx 4.23.1, Node 22.14.0, pnpm 11.17.0, capture date — plus the IV.3 disclosure that error wording
  is approximated.
- **The renames rode along, as scheduled.** *Contract* is gone from all seven uses (the port rename's
  sibling: the wire rules are "the API's rules" / "the request shape"). The base-URL "seam" wording is
  now "configuration point", in the lesson, the map note and its diagram label.
- **Stale ops removed:** the corepack/admin-terminal install route (pnpm 11.17.0 is global since
  2026-07-25) and "exercises 01–08" (the lab holds 01–07).
- **44 em-dashes to 0.** The three §1 bold-led multi-sentence bullets became three short paragraphs.
  The footer's "That conversation is the course" line is gone, as it is from 0004.
- **Term notes rewritten:** `es-modules`, `lockfile`, `strict-mode` (10 errors → 0, banned word
  *harness* removed from lockfile). The map note was rewritten and records the demotions.
- **Linter behaviours reconfirmed for the next rewrite:** PARA-7 counts the "If you keep only N
  sentences" opener toward the five-sentence limit, so the compression is opener plus four. The
  sentence splitter still glues a sentence that opens with a lowercase code identifier onto the one
  before it — hit twice in the term notes, fixed with ordinary-word openers.
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Four
  warnings kept on judgment: three SENT-6 hits are verb phrases, and `api-key-authentication`'s
  *Proving identity…* opener is the house definition form (the 2026-08-12 ruling on 56 notes). Quiz
  option "The element type, exactly as declared" kept: *exactly* is literal there, not an intensifier.
- **Diagrams not re-rendered:** the lesson's gates diagram is unchanged from the shipped, rendering
  version; the map note's label change is text-only. Both blocks are semicolon-free per the 2026-07-30
  house rule.
- **Not touched:** lab `01-raw-http` and its README (every number in the lesson matches the captures
  and the code constants), `ROADMAP.md`, `course-module-graph.md` (no status changed), and all term
  frontmatter statuses and dates.
- **Still to rewrite:** 0003 — gated on the same demotion question for its own arrivals
  (`api-version-header`, `error-boundary`, `narrowing` are the NOTES 2026-08-16 candidates; today's
  decision is the precedent) — and 0006b, still slated for demotion to a reference page.
- Still your file, still untouched: `02-model-client-sdk/src/cilent2.ts` keeps `pnpm -r typecheck` red.

## Update 2026-08-18 — lesson 0003 rewritten to the profile; three terms demoted (user decision); retitled

The 2026-08-08 readability rewrite reached lesson 0003. It went from 1,647 words, 24 errors and 16
warnings to **1,994 words, 0 errors and 0 warnings**. The whole twelve-file cluster (lesson, map note,
nine term notes, module graph) lints at 0 errors. Scope was kept: both diagrams, the chore-by-chore
table, all measured numbers, and the full quiz/classification apparatus survive.

- **The gating decision landed, matching the 0002 precedent.** The user chose the recommended
  demotion: [[api-version-header]], [[error-boundary]] and [[narrowing]] are ordinary vocabulary now
  (`lesson: ""`, bodies/statuses/dates untouched, demotion dated in each note). Lesson 0003 keeps
  exactly six Technical Names: [[api-client]], [[request-options]], [[typed-error]],
  [[declaration-file]], plus the 0001 arrivals [[retry-with-backoff]] and [[cancellation]] — each now
  has a `<dfn>` of 20 words or fewer, which none had.
- **Retitled by user decision:** *The SDK Absorbs the Six Responsibilities*. "The six" is a TERM-2
  banned coinage; the spine's name for the thread is ordinary English. Filename and links unchanged
  (0006a precedent). ROADMAP row and module-graph node updated to the new title; no status changed.
- **Wire truth (III.1) was unpaid and is now paid with a new measurement.** A logging server on a
  private port (8899) captured the SDK's real request next to the raw client's. Finding: the shipped
  lesson's "byte-for-byte exercise 01's request" claim was half wrong. The **body** is byte-for-byte
  identical (102 bytes); the **headers** are a superset (`User-Agent: Anthropic/JS 0.113.0` plus
  eight `X-Stainless-*` telemetry headers, all ignored by the mock). Lesson §1, quiz Q1, Diagram 1
  and the map note now state the corrected claim; capture script left in the session scratchpad.
- **The missing constitutional apparatus was added, not just slop removed:** a mission callout naming
  the thread and `S4 (model calls)` (II.2/TERM-7); the one-sentence ①–⑥ key (2026-08-12 ruling); a
  signature table for `import → new Anthropic → client.messages → .create` with the overload note and
  the signature-vs-implementation sentence (III.3); the `APIError` declaration beside a caught
  `RateLimitError` value (III.4); a new-vs-reprise callout and a bounded four-sentence compression
  (III.8); one status table telling today's truth — the gateway (lesson 0006), runtime validation
  (lesson 0005) and streaming (lesson 0004) are implemented, and the stale "Phase 1 will…" framing is
  gone (III.9/PARA-6); and a footer pin — SDK 0.113.0, Node 22.14.0, pnpm 11.17.0, capture date —
  with the IV.3 mock-wording disclosure.
- **49 em-dashes to 0.** The §3 bold-led three-sentence bullets became paragraphs; the footer's "That
  conversation is the course" line is gone, as it is from 0002 and 0004. Banned metaphors removed in
  my own draft during the judgment pass, not just inherited ones: *escape hatch* (twice), *one
  attempt dies*, *loses to the latency*.
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Four
  warnings kept on judgment: the *Stopping…*/*Convincing…* definition openers are the house form
  (2026-08-12 ruling), *Narrowing checks your code paths* opens with the term as a noun, and
  *Knowing which knob…* is a gerund subject, not a participle clause.
- **Diagrams not re-rendered:** Diagram 1 keeps the shipped structure with label text changes;
  Diagram 2's note text swapped em-dashes for commas. Both blocks are semicolon-free per the
  2026-07-30 house rule. Same disclosure as the 0001/0004 rewrites.
- **Not touched:** lab `02-model-client-sdk` and its README (every number in the lesson matches the
  2026-07-24 measured runs), term-note frontmatter statuses and dates, and `ROADMAP.md` statuses.
- **Still to rewrite:** 0006b only, still slated for demotion to a reference page. Lessons 0001–0006
  and 0007–0009 now all pass the profile.
- Still your file, still untouched: `02-model-client-sdk/src/cilent2.ts` keeps `pnpm -r typecheck` red.

## Update 2026-08-20 — lesson 0010 shipped: the loop learns to wait

Lesson 0010 (*Approval Gates and Permissions*) continues lab `07-tool-loop` with Parts G–I. 1,932
words, 0 errors, 8 warnings from `tools/lesson-lint.mjs`; the map note and both term notes pass 0/0.
Two new Technical Names against a budget of six: `approval-gate` and `default-deny`. Zero em-dashes in
prose, two diagrams, both render-verified 3× in headless Edge against the vendored mermaid.

- **The design decision of the session: the gate is a pure function plus a second port.** Permission
  gets a third level — `approvalRequired`, a spec field defaulting empty, constrained by a second
  refinement (approvalRequired ⊆ allowedTools, refused at admission). `approval.ts` holds
  `gateToolCall` (spec in, `not_permitted | auto | hold` out) and `ApprovalPort`
  (`decide(call) → "approved" | "denied"`). The model gateway, the adapter and the mock are untouched:
  the wire has no approval field, which is the lesson's wire-truth centrepiece.
- **A held call's wait races the job's bounds** via the same AbortController lesson 0009 armed
  (`raceBounds` in `supervisor.ts`). Part I wires an approver whose promise never resolves under a
  2000 ms deadline: `out_of_time` at ~2018 ms, the read-only tool had already run, the writeback shows
  `held when the job ended`. Default deny applies at `allowedTools` (0007's empty default) and at the
  port (no approver wired → denied; Part H's closed stdin → denied, caught not crashed). The empty
  `approvalRequired` default is deliberately permissive — the review below fixed my first draft, which
  had miscounted it as a third deny instance.
- **Part H is the course's first interactive lab step**: `runTask` pauses a live job at a terminal
  `[y/N]` prompt (node:readline/promises). Measured through a logging proxy: the approved and denied
  second requests are byte-identical except the one `tool_result` block; denied cost 229 tokens vs
  approved 221, the difference being the longer denial sentence resent in the transcript. Verified by
  piping timed input through Git Bash (`(sleep 4; echo n; sleep 8) | pnpm job h`) — PowerShell 5.1
  pipes close stdin early and readline throws ERR_USE_AFTER_CLOSE; the catch now maps that to a denial.
- **Backwards-compatible labels, deliberately.** `toolRuns` keeps `ran`/`refused` for ungated calls, so
  Parts A–F reproduce their lesson 0008/0009 numbers byte-for-byte (re-run as regression: 217, 95, 65,
  gave_up-at-2, 191/190 with 46 chars, ~2412 ms with 24 chars). New labels only on new paths:
  `ran (approved)`, `denied by the operator`, `denied by default`, `held when the job ended`.
- **The lesson-0007 refinement caught my own first spec draft** (default maxTokens 1024 > ceiling 600)
  before any code ran — the admission gate doing its job against its own author.
- **Recall debt paid:** the user's lesson 0009 say-it answers (learning-records/0012) are all correct
  at mechanism level; evaluation appended. **Promoted to `demonstrated` (1):** [[termination]] (answer
  3 is the term exercised). **Held at `introduced`:** [[partial-artifact]] — untouched by those
  answers; cleanest workout is lesson 0011's landing/trace work.
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The six
  SENT-5 warnings are classification labels (*Refusing a spec that gates…*) — noun phrases naming a
  decision, the same kept pattern as 0008/0009. The two SENT-6 warnings are verb phrases, kept.
- **Ops notes:** verification ran on a private mock (`PORT=8899`) plus a logging proxy on 8898; both
  stopped afterwards, nothing holds 8787. The per-edit lint hook again reported intermediate states
  mid-fix; the fresh linter run is the truth.
- Still your file, still untouched: `02-model-client-sdk/src/cilent2.ts` keeps `pnpm -r typecheck` red.
- Bookkeeping: ROADMAP row 0010 ✅ with the three-level win named, 0011 flipped to ▶; module graph
  synced (phase banner, M10 detail, artifact graph `gates ✅ 0010`, S5 row).

### What the two-axis review caught, and what I did about it

The review ran before shipping, third lesson running, and again earned its keep where the linter
cannot: truth and judgment rules. All accepted findings are fixed in the shipped text.

- **The lesson contradicted its own definition of default deny.** §2 counted the empty
  `approvalRequired` default as a deny instance; by the lesson's definition it is the opposite —
  permissive, so ungated jobs run unattended. The lesson, the term note, the README and this file all
  count two instances now (allowedTools, the port) and name the permissive exception as deliberate.
- **The S5 gloss drifted.** Lesson 0008 glossed S5 as "(the loop iterates)"; 0010 had invented a second
  gloss "(tool calls pass a gate)". One step, one gloss: aligned to 0008's across the lesson, the term
  note and the map note.
- **TERM-5: "gate" was verbed** in three governed places ("a spec that gates a tool…"). All are now
  "requires approval for". The README's "gated it" stays — the profile does not govern READMEs.
- **III.4 was half-paid:** `ApprovalPort` had a declaration and no runtime value. Part G's
  `denyEverything` now sits beside it, marked abridged.
- **Two rhetorical lines flattened** ("no exception for politeness", "Read the report's first line…"),
  plus the README's H-approved row now quotes the mock's full answer instead of its tail.

Declined, with reasons, so the next reviewer does not re-raise them: extracting the three
`boundHit` → outcome mappings in `supervisor.ts` into one classifier (each site carries a different
teaching note, and the duplication is three two-line ifs); deduplicating the admission boilerplate in
`main.ts` (it is the established per-part teaching pattern since Part A); and hardening Part H against
spec-order changes (the mock asks for the first declared tool by design, and README step 12 teaches
through that knob). The 0008 "queues for a human" promise is met as a blocking prompt, not a queue;
the status table says so and Phase 3 owns the browsable queue — recorded here rather than papered
over. The double-dot learning-record filenames (0010–0012) are the user's files, left as they are.

## Update 2026-08-25 — lesson 0011 shipped: the run becomes a file

Lesson 0011 (*The Trace Is What Happened*) continues lab `07-tool-loop` with Parts J–L. **2,000 words
exactly, 0 errors, 3 warnings** from `tools/lesson-lint.mjs`; the map note and both term notes pass
0/0. Two new Technical Names against a budget of six: `trace` and `json-lines`. Zero em-dashes in
prose, one diagram, render-verified 3× in headless Edge against the vendored mermaid.

- **The design decision of the session: the trace is the job's third port, written at the moment.**
  `trace.ts` holds a 7-arm `kind`-discriminated Zod union (`job_started`, `call_started`, `reply`,
  `gate`, `approval`, `tool_result`, `job_ended`), `TracePort { append }`, the per-line reader, and
  the resume rebuild. The supervisor emits through `report()` as the single `job_ended` choke point,
  so a crash writes no ending — and a missing `job_ended` is itself the diagnosis. The sink in
  `main.ts` appends one JSON line per event with `appendFileSync` (survives process death, not power
  loss — fsync skipped, disclosed in the lesson footer). No `seq` field: the line number is the
  sequence, taught as a property of JSON Lines.
- **Resume semantics settled: the ledger and call numbering carry, the clock restarts.** Rationale
  taught in the lesson: time lost is gone either way, tokens spent stay spent. `rebuildResumePoint`
  takes transcript from `reply`/`tool_result` events, spend from `job_ended` (which holds the
  aborted call's estimate), calls from `call_started` (an aborted call was billed, so it counts). A
  trailing unanswered model-ask turn is dropped and simply re-asked. The resumed run's `job_started`
  carries `carriedCalls`/`carriedTokens` and writes its own file.
- **Measured, not asserted:** Part J re-runs Part A's job with a trace wired — report unchanged at
  217 tokens, 8 events in the file. Part K diagnoses tight-budget from the file alone (+1709 ms
  `call_started` with no `reply` = where the abort landed); tampering `"tokensSpent":191` to a
  string yields `line 7 REFUSED … invalid_type` while the other six lines still read — 0005's drift
  on Hermes's own record. Part L: run 1 `out_of_time` at 183 tokens with a 24-char partial; rebuilt
  `operator → model → tools`; run 2 lands as call 3 at 335 total. Wire truth: the `request-id`
  response header (captured, `req_mock_0001` on a fresh mock) is the trace's only join to the
  provider's logs; the aborted call consumed `req_mock_0002`, which the trace shows only as a
  `call_started`.
- **No mock change this lesson** — first lesson since 0007 to need none: the trace is Hermes-side
  only. Parts A–I re-ran as regression and reproduce their numbers (217, 95, 65, gave_up-at-2,
  191/190 with 46 chars, ~2405 ms, 136 landed, ~2003 ms). With no trace wired, `record` is a no-op.
- **Recall debt paid:** the user's lesson 0010 say-it answers (learning-records/0013) are all
  correct at mechanism level; evaluation appended. **Promoted to `demonstrated` (1):**
  [[approval-gate]]. **Held at `introduced`:** [[default-deny]] — no answer states the rule itself;
  its workout is 0011's say-it or the next lab. [[partial-artifact]] still held; 0011's say-it Q3
  (what the trace kept, what resume does with it, what nobody holds) is its designed workout.
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The
  three kept SENT-5 warnings are gerund subjects (*Reading a trace back is a parse…*), the same kept
  pattern as 0003's. III.3 got a light touch for `appendFileSync` (one declaration-reading sentence,
  no table), matching 0010's `node:readline` precedent — no new SDK surface this lesson.
- **The budget bit hard.** First draft: 2,230 words. It shipped at 2,000 by cuts, not compression of
  scope: the seen-instance paragraph (the reprise callout already carries it), a metadiscourse
  opener ("One rule keeps this lesson in its lane" — PARA-4 anyway), reader-guidance sentences, and
  the 8-event listing moved into a code block, which the linter does not count.
- **Ops notes:** verification ran on a private mock (`PORT=8899`), restarted before each measured
  capture so request ids start at 0001; stopped afterwards, nothing holds 8787 or 8899. `traces/`
  is gitignored (`hermes-sdk-lab/.gitignore`); generated traces were deleted after verification so
  the user's first runs start clean.
- Still your file, still untouched: `02-model-client-sdk/src/cilent2.ts` keeps `pnpm -r typecheck`
  red. Still pending from 2026-08-08: 0006b's demotion to a reference page.
- Bookkeeping: ROADMAP row 0011 ✅ with the trace win named, 0012 flipped to ▶; module graph synced
  (phase banner, M11 detail, artifact graph `trace ✅ 0011`, S7 row).

## Update 2026-09-01 — lesson 0012 shipped: the loop runs green offline; Phase 1 complete

Lesson 0012 (*Offline by Construction*) opens lab `08-tested-adapters` and closes Phase 1.
**1,993 words, 0 errors, 3 warnings** from `tools/lesson-lint.mjs`; `fixture.md` passes 0/0, the
map note 0/2. One new Technical Name against a budget of six: `fixture`. Zero em-dashes in prose,
one diagram, render-verified 3× in headless Edge against the vendored mermaid.

- **The design decision of the session: the tests import exercise 07's sources, and fixtures are
  recorded, never hand-written.** `08-tested-adapters` is a new workspace package (vitest 3.2.7 is
  the one new dev dependency) whose six suites import `../../07-tool-loop/src/*` directly — no
  copy, so no second loop to diverge. The wire seam is the SDK's `fetch` constructor option
  (`Fetch = (input, init?) => Promise<Response>`, verified in the installed `client.d.ts`):
  `replayFetch` serves recorded responses and captures what the SDK sent. The recorder
  (`record-fixtures.ts`) runs the **real adapter and supervisor** against the exercise 01 mock
  through a recording fetch, so each fixture's request is what the adapter truly sent. Five
  fixtures: the audit job's two calls, a 429, a 401 (elicited by a `null` default header deleting
  `x-api-key`), and a derived stop_reason tamper. `maxRetries: 0` in both wirings, or the SDK
  retries a 429 into an exhausted script — that became quiz Q3.
- **Measured, not asserted:** 29 tests, 6 files, all green with nothing listening, ~12 s. The
  capstone replays Part A's whole job and reproduces its live numbers (2 calls, 217 tokens,
  lesson 0011's 8 trace events) and the regenerated second request is **byte-identical** to the
  recording. Both README break-experiments were run before being taught: the tampered
  `output_tokens` string fails exactly 1 test (call 2 ends `gave_up`, `reply refused at the
  boundary`), and commenting out the supervisor's model-turn push fails 3 tests across 2 suites.
  Re-recording against a fresh mock reproduced every fixture with only `recordedAt` changing.
  `07-tool-loop` is untouched (the supervisor edit was reverted and verified by diff).
- **07 regression rides inside the suite now:** the supervisor/spec/trace tests pin Parts A–L's
  behavior (cap, ceiling, both denials, approval, trace order, resume round trip) as executable
  assertions rather than README numbers alone.
- **The term gate met a course-made collision.** *Fixture* already shipped in two senses: the
  mock's canned `Message` (lessons 0002–0004) and "recorded fixtures" (0002's mission callout,
  0006's quiz, 0011's footer). Registered once with a definition covering both: *recorded data
  that a test replays in place of the live exchange that produced it*. No retro-edits.
- **One step, one gloss, again:** the first draft coined a second S9 gloss ("runs scored against
  golden tasks"); aligned to the module graph's existing "(scoring the run)" in all three new
  files — the same drift the 0010 review caught for S5.
- **Recall debt paid:** the user's lesson 0011 say-it answers (learning-records/0014) are all
  correct at mechanism level; evaluation appended. **Promoted to `demonstrated` (2):** [[trace]]
  (all three answers), [[partial-artifact]] (answer 3 was its designed workout and passes it).
  **Held at `introduced`:** [[json-lines]] (untouched; its workout is 0012's fixture files) and
  [[default-deny]] (still unstated; next workout is 0012's say-it).
- **Judged rather than measured, per Article VIII.6:** SENT-3 (passive) read by eye; SENT-2,
  PARA-2, PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18
  judged. The three kept lesson warnings: two SENT-5 hits are a gerund subject (*Reading a
  fixture back…*) and a noun opener (*Timing:*), and the SENT-6 hit (*pairing id came back*) is a
  verb phrase. The map note's two warnings are the same two SENT-5 patterns.
- **Ops notes:** the mock ran twice on `PORT=8899` (record, re-record) and was stopped both
  times; nothing holds 8787 or 8899. `pnpm typecheck` in 08 is clean and checks the imported 07
  sources too. The per-edit lint hook again reported intermediate word counts mid-trim; the fresh
  linter run is the truth.
- **The long-standing typecheck blocker is gone:** `cilent2.ts` no longer exists, and
  `pnpm -r typecheck` is green across all eight packages, measured this session. Yours and
  untouched: the deleted `help_for_claude.md` and a trailing-space edit in
  `07-tool-loop/src/main.ts`, both uncommitted. Still pending from 2026-08-08: 0006b's demotion
  to a reference page.
- Bookkeeping: ROADMAP row 0012 ✅ with the measured win named, Phase 1 header flipped to
  *complete, 7 of 7*, Phase 2 header now *gate met 2026-09-01*; module graph synced (phase
  banner, M12 detail, artifact graph `offline suite ✅ 0012` feeding evals, S9 row, both
  lesson-map lists).

### What the two-axis review caught, and what I did about it

The review ran before committing, fourth lesson running. All accepted findings are fixed in the
shipped text; the suite, typecheck and linter re-ran green after them, and the diagram re-rendered
after its label change.

- **Provenance wording was loose (spec axis).** The lesson said "records five exchanges" while
  the recorder's own comment says scenario 5 is DERIVED, a scripted tamper. Now "records four
  exchanges, derives a fifth", and the diagram label no longer says "recorded" for all five. The
  README and term note were already accurate.
- **Banned phrase the linter missed:** "pays one more price" ("one more" is on the profile's
  list). Gone, with three metaphor cleanups beside it ("the live mock's territory", "a green test
  with its name on it", "Green is the claim").
- **BAN-6 synonym cycling:** one referent wore "stand-in" and "double" in the same lesson.
  Unified to *stand-in* (the registered [[test-double]] stays a term note, not lesson prose), and
  the mission callout's "fifth surface" now matches §2's "fifth boundary".
- **Duplicated capture logic (standards axis, code):** `KEPT_REQUEST_HEADERS` and the
  request-capture shape existed in both `replay.ts` and `record-fixtures.ts` — the one
  duplication that could quietly weaken the byte comparisons if the copies drifted. The replayer
  now exports both, and the recorder imports them.

Declined, with reasons, so the next reviewer does not re-raise them: deduplicating the offline
client wiring across `adapter.test.ts` and `loop-offline.test.ts` (the capstone deliberately
shows its whole wiring in one test), the thrice-repeated spec load/admit block and `MODEL`
literal (per-file teaching visibility, the established lab pattern), and vitest's `^3.2.0` caret
beside the verified 3.2.7 (the sibling packages pin the SDK the same way, and the lockfile holds
it). Judged and kept, per Article VIII.6: vitest's two-sentence III.3 light touch (the 0011
`node:readline` precedent — the full signature table went to the `fetch` option, which is the
surface that matters here), and the closing compression's use of *port*, *fake* and *mock*
(PARA-7 read as barring terms no lesson defined; all three are defined reprises, the same reading
every shipped compression relies on).

## Update 2026-09-01 — Phase 2 resource gap resolved (evidence-schema sources)

The RESOURCES.md gap "Graph RAG evidence-schema design references" is closed. Three written sources
now sit in the Knowledge section, ranked by trust: **W3C PROV-DM** (W3C Recommendation — the anchor:
entity/activity/agent, derivation chains, bundles), the **nanopublication guidelines** (assertion /
provenance / publication-info split — the published mirror of "the three graphs never merge"), and
the **LEDGER preprint** (arXiv 2608.18398, CMU + LLNL, Aug 2026 — claim-to-evidence trace graphs for
LLM agent audits; preprint-level trust only).

The practice side to compare against is the user's `C:\Code\el_nino\dev_graph` (surveyed this
session). Key finding: it is a closed corpus — 229 files, essentially zero external literature cited
(only Alpaca and Anthropic API docs) — so the comparison against published sources is genuinely new
ground, not a re-derivation. Its strongest specimens for a Phase 2 compare-against-practice exercise:
`schemas/Runtime Decision Record Schema.md` (content-addressed ids, wrap-by-reference, three-valued
guard outcomes, fail-closed verdict biconditional), `schemas/Runtime Ledger Schema.md` (append-only
hash-chained ledger), `schemas/Gold DecisionPacket v0 Schema.md` (per-citation staleness and
revision-risk, confidence trust trace), and `decisions/ADR - JARVIS GraphRAG Integration.md` §3
(cite-or-abstain with evidence-class annotations). Its `CLAUDE.md` confidence lifecycle
(promotion/demotion state machine over `confirmed | single-source | inferred | speculative |
experimental`) is directly comparable to PROV-DM's derivation/trust story. Weakest specimens, useful
as before/after contrast: `Decision Packet Schema.md` and `Evaluation Scorecard Schema.md` (the old
generation — no ids, no versioning, no provenance).

## Update 2026-09-02 — Phase 2 opened; lesson ids 0013–0016 assigned

Phase 1 completed 2026-09-01 (lesson 0012) and the Phase 2 prerequisite (evidence-schema source)
resolved the same day, so Phase 2 — Graph RAG through MCP — is now open. ROADMAP.md's planned arc
became a lesson table: **0013 MCP Anatomy** (lab `09-mcp-server`, ▶ next up), **0014 Evidence With
Provenance** (lab `10-graph-evidence` — the Zod evidence schema designed against W3C PROV-DM and the
`dev_graph` practice surveyed 2026-09-01), **0015 Test It Without an LLM** (lab 10 continues), **0016
Evidence Enters the Loop** (lab `11-evidence-in-the-loop` — scenario step S2 goes live). Only 0013 is
firm; 0014–0016 remain placeholders per the roadmap's firmness gradient. Lab numbering continues
after `08-tested-adapters`. `wiki/course/course-module-graph.md` gained the Phase 2 module detail and
the phase-graph node flipped to open, per the sync duty.

## Update 2026-09-02 — lesson 0013 shipped: the tool leaves the process; Phase 2 underway

Lesson 0013 (*MCP Anatomy*) opens lab `09-mcp-server` and starts Phase 2. **1,911 words, 0
errors, 2 warnings** from `tools/lesson-lint.mjs`; the map note passes 0/2 and all four term
notes 0/0 (one warning on json-rpc.md). Four new Technical Names against a budget of six:
`mcp`, `resource`, `transport`, `json-rpc`. Zero em-dashes in prose, two diagrams,
render-verified 3× in headless Edge (2 SVGs each run).

- **The version decision of the session: teach the v2 SDK.** `@modelcontextprotocol/sdk` 1.30.0
  and the new split packages went out the same day (2026-07-27), and the official docs now teach
  v2. The lab pins `@modelcontextprotocol/server` 2.0.0 (zod-v4 native, fits the course's zod
  4.4.3). Signatures verified against the installed `.d.mts`, not the docs alone: `registerTool`
  (non-deprecated `z.object` form; the raw-shape form is deprecated), `registerResource`'s two
  declarations (string → `RegisteredResource`, `ResourceTemplate` → `RegisteredResourceTemplate`
  — the lesson's overload example), `connect(transport)`. `serveStdio` exists as a second entry
  style; the lab uses the explicit transport form the docs' minimal example uses.
- **The lab's teaching move is the lesson 0002 move at the new layer:** `probe.jsonl` pipes seven
  raw JSON-RPC frames into the server before any client library appears. Measured: answers
  arrive out of order (ids 1, 2, 5, 6, 4, 3 — async handlers), the Zod schema travels in
  `tools/list` as JSON Schema (`minLength`, `default: 5`, `required`), `query: 42` refused
  in-band (`isError: true`, before the handler), unknown URI refused as protocol error
  (`-32603`). All numbers in lesson and README come from these runs.
- **A folklore claim died under verification:** "a stray `console.log` breaks the stdio client"
  is false for this stack. Measured: the bare line lands between frames, and both the raw probe
  and Inspector 2.4.0 tolerate it. The README teaches what was measured and keeps the stdout
  rule on its true ground (the transport owns stdout; other clients need not recover). Break
  experiments 2 (missing field → `received undefined`) and 3 (`.max(500)` travels on the next
  list) were also run before being taught.
- **Scope held for 0014/0015:** no provenance fields, no scripted MCP client, no vitest suite in
  09 (labs 01–07 precedent; 08 remains the only suite). The graph is an eight-node stand-in and
  the lesson's footer says so. Verification used Inspector CLI 2.4.0 (`--cli`), which wants Node
  ≥22.19 and warns on the user's 22.14, then works — disclosed in README and footer.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The
  five kept warnings across the cluster are two table headers ("Meaning …") the linter reads as
  participle openers and three gerund subjects ("Calling with…", "Reading…", "Diagnosing…"), the
  same kept class as 0011/0012. Linter quirk found: a markdown bullet that opens with inline
  code glues to the previous sentence — worked around by starting those bullets with words.
- **Recall debt paid:** the user's lesson 0012 say-it answers were found in the repo as
  `learning-records/0015` and are all correct at mechanism level; evaluation appended.
  **Promoted to `demonstrated` (2):** [[fixture]] (all three answers) and [[fake]] (answer 1 is
  a complete account of its depth and blind spot). **Held at `introduced`:** [[json-lines]]
  (format untouched) and [[default-deny]] (the rule is still never stated; 0013's gate-free
  surface offers no workout, next chance is lesson 0016).
- **Ops notes:** `pnpm -r typecheck` green across all nine packages. Exercise 08's 29-test suite
  re-run green this session (regression). No mock, no port, nothing to stop — the MCP server
  lives only while a pipe holds it open. npx had a stale Inspector 1.0.2 cached; the README and
  the `inspect` script pin `@modelcontextprotocol/inspector@2.4.0` to dodge it.
- Bookkeeping: ROADMAP row 0013 ✅ with the measured win named, 0014 flipped to ▶, Phase 2 header
  *1 of 4 shipped*; module graph synced (phase banner, N13/N14 detail, artifact graph EV node,
  S2 row, lesson-map lists).

## Update 2026-09-10 — lesson 0014 shipped: evidence gains provenance; the knowledge graph gets a port

Lesson 0014 (*Evidence With Provenance*) opens lab `10-graph-evidence`. **1,993 words, 0 errors,
2 warnings** from `tools/lesson-lint.mjs` (the two kept table-header warnings, same class as
0011–0013); the map note and all four term notes pass 0/0. Four new Technical Names against a
budget of six: `provenance`, `evidence-item`, `derivation`, `confidence`. Zero em-dashes in
prose, two diagrams, render-verified 3× in headless Edge (2 SVGs each run, no Mermaid errors).

- **The design decision of the session: PROV-DM's three relations become three fields, and
  its nouns do not become words.** `wasAttributedTo` → `sources`, `wasGeneratedBy` →
  `generatedBy`, `wasDerivedFrom` → `derivedFrom`. PROV-DM's *agent* collides with the course's
  use of the word (Phases 5–6), so the field is `sources` and *agent* appears only in the
  collision table. PROV-DM's *bundle* is used in ordinary English for the query answer's header
  (assembledBy · snapshot · assembledAt) and was not registered, to keep the term count at four.
  Verified against the W3C Recommendation of 30 April 2013 (definitions quoted in the lesson's
  first table were fetched this session, not recalled).
- **dev_graph practice adopted verbatim, and labelled as such.** The five confidence labels
  (`confirmed | single-source | inferred | speculative | experimental`) and the promotion table
  come from `C:\Code\el_nino\dev_graph\CLAUDE.md`, Confidence Lifecycle. The first promotion
  step ("single-source → confirmed: a second independent source corroborates") is a Zod
  refinement, `confirmed needs at least two sources`, path `provenance.confidence`. The seven
  source kinds map dev_graph's `evidence` enum (`ADR` → `adr`, `layer2` dropped as
  project-specific, `test` added). The lesson's status table grades both as **accepted**
  against the dev_graph record and says the labels are not PROV-DM. Content-addressed ids
  (dev_graph's Runtime Decision Record) were considered and cut for budget; the lab uses the
  canonical id.
- **The lab's teaching move is lesson 0006's port/adapter at the evidence boundary, plus a
  parse on the way out.** `graph-port.ts` (`KnowledgeGraph`: `search` → bundle, `node` → item
  or undefined; a miss is an empty bundle, never a throw — ADR JARVIS §3's cite-or-abstain).
  `export-adapter.ts` parses `data/graph-export.json` against `ExportSchema` written in
  dev_graph's spellings (snake_case, `canonical_id`) and translates once in `toItem`. The
  export is a hand-written stand-in for dev_graph's `graph.json`; the Python exporter is
  **planned** and the lesson says so. `server.ts` registers `search_evidence` with
  `outputSchema: EvidenceBundleSchema` and returns `structuredContent`.
- **Measured before taught** (`@modelcontextprotocol/server` 2.0.0, zod 4.4.3, vitest 3.2.7):
  probe answers arrive as ids 1, 2, 5, 6, 3, 4; the `tools/list` reply carries the output
  schema with the seven kinds, `minItems: 1` and the `date-time` pattern, **and no refinement**
  (JSON Schema cannot express it — taught as "the rule guards the boundary but does not
  travel"); a handler that drops `assembledBy` fails **in-band**, `isError: true`, `Output
  validation error: … expected object, received undefined` — verified in the SDK source
  (`validateToolOutput` → caught → `createToolError`); an export row marked `confirmed` on one
  source stops the server at wiring; `sourcePaths` for `source_paths` is refused at
  `nodes[1].source_paths`; `resources/list` returns eight items named by claim.
- **Scope decision: a vitest suite in lab 10, unlike 09.** The `/implement` skill asked for
  TDD at agreed seams, and the schema *is* the seam 0015 and 0016 will test against, so the
  rules were pinned red-first: 18 tests in two files (schema rules, the export boundary, the
  translation, the injected clock, the JSON-Schema conversion dropping the refinement). This
  does not pre-empt 0015: no fake adapter, no recorded fixtures, no scripted client exist yet.
- **Workspace fix:** `pnpm-workspace.yaml`'s `"0*"` glob stopped matching at the tenth
  exercise — `pnpm install` reported "already up to date" and left `10-graph-evidence` without
  `node_modules`. Added `"1*"` with a comment. `pnpm -r typecheck` green across all ten
  packages; exercise 08's 29 tests re-run green.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged.
  Budget was hit by cutting, not compressing: the first draft was 2,282 words; the PROV-DM
  meaning column, two layer-table rows, two status-table rows and the content-addressed-id
  discussion were removed, per Article VII's subtraction rule.
- **Recall debt paid:** the user's lesson 0013 say-it answers were in the repo as
  `learning-records/0016`, all three correct at mechanism level; evaluation appended.
  **Promoted to `demonstrated` (2):** [[mcp]] and [[resource]]. **Held at `introduced`:**
  [[transport]] (its two rules not exercised) and [[json-rpc]] (id-matching untouched); lesson
  0015's scripted client is the next workout for both. Still held from earlier: [[json-lines]],
  [[default-deny]].
- Bookkeeping: ROADMAP row 0014 ✅ with the measured win named, 0015 flipped to ▶, Phase 2
  header *2 of 4 shipped*; module graph synced (phase banner, N14/N15 detail, EV node, S2 row,
  lesson-map lists). Lab 09's `graph.ts` comment ("provenance arrives in lesson 0014") left as
  shipped history.

### What the two-axis review caught, and what I did about it

- **Article IV.1, hard:** `vitest 3.2` is not an exact pin. Now `3.2.7` (the lockfile's
  resolution) in the footer, README, map and here; the README's verified line also names
  Inspector 2.4.0, which step 3 uses.
- **Article III.3/III.4, hard:** the `KnowledgeGraph` port and `EvidenceBundleSchema` were
  paraphrased, never declared. Both now appear as a side-by-side declaration block after the
  port paragraph, with the object path in prose (import the adapter → construct it over the
  export → hold it as the port → call `search`). Code blocks are outside the word count, so
  the budget held: 1,987 words after the fixes.
- **Article III.1, partial:** the `tools/call` request was a comment and the `tools/list`
  reply carrying `outputSchema` was described, not shown. The wire block now opens with both
  frames as measured.
- **Article III.5, a collision I missed:** lesson 0012's callout already claims "a fifth
  surface" for the fixture file. The export is the **sixth**; callout, map and the test file's
  header now say so.
- **ROADMAP Phase 2 guardrail, partial:** the lesson never said which record provenance belongs
  to. One sentence in the callout now does: provenance describes what Hermes knows; what it did
  stays in lesson 0011's trace, a separate file. Paid for by cutting a "here is the schema"
  sentence (PARA-4 anyway) and three short trims.
- **Quiz option lengths (NOTES preference):** Q4's correct option was longest by 5 chars, a
  format clue; Q3 spread 8. Balanced to Q3 97–101, Q4 84–88.
- **Aliases:** `PROV-DM` on `provenance.md` and `evidence bundle` on `evidence-item.md` made a
  standard resolve to a concept and a bundle to an item (TERM-3). Both removed; *bundle* stays
  ordinary English, as decided above.
- **Lab smells, all fixed:** `server.ts` listed resources via `search("", 20)` (a magic limit
  that would truncate past 20) — the port gained `all()`; the adapter kept two parallel arrays
  with a dead `undefined` filter — now one `entries` array of `{row, item}`; `toItem` took the
  whole export for two fields — now `(row, snapshot, exportedAt)`; the test's "raw" export was
  produced *after* the parse it meant to bypass — now `readFileSync` + `JSON.parse`. Re-verified:
  18 tests, `tsc` clean, probe order and numbers unchanged, `resources/list` still 8.
- **Not changed:** the status table sits at the end of §3, before the exercise, as in 0013
  (precedent); the kicker's `lab exercise 10-graph-evidence` matches 0013; the `ActivitySchema`
  one-value enum stays, because a client reads it from the wire and a new activity is a schema
  change (comment reworded to say that instead of promising more values). The stray trailing
  space in lab 09's `server.ts` pre-dated this session and was reverted rather than committed.

## Update 2026-09-20 — lesson 0015 shipped: the surface is proven with no LLM; Phase 2 is 3 of 4

Lesson 0015 (*Test It Without an LLM*) continues lab `10-graph-evidence`. **2,000 words, 0 errors,
0 warnings** from `tools/lesson-lint.mjs`; the map note and both term notes pass (one SENT-6
warning on `in-memory-transport.md`, a false positive on "server inside one process"). Two new
Technical Names against a budget of six: `mcp-client`, `in-memory-transport`. Zero em-dashes in
prose, two diagrams, render-verified 3× in headless Edge (2 SVGs each run, no Mermaid errors).

- **The design decision of the session: three guards on one answer, counted from the client's
  side.** Lesson 0014 measured that the two-sources refinement does not travel in `tools/list`.
  With a client in hand, the guards are: (1) the server's Zod output parse, refinement runs,
  refuses in-band; (2) the SDK client's own check of `structuredContent` against the advertised
  JSON Schema inside `callTool`, **no refinement** — verified in the compiled source of
  `@modelcontextprotocol/client` 2.0.0 (`_compileOutputValidator` → AJV → `ProtocolError`
  "Structured content does not match the tool's output schema"), not only in the docs; (3) the
  client's own `EvidenceBundleSchema.parse`, refinement runs again, and the only one that yields
  a typed value, because `structuredContent` is declared `unknown` on the client. Guard 2 never
  fires against our server (guard 1 is stricter and earlier) and the lesson says so.
- **Lab refactor, deliberate and bounded:** `server.ts` split into `build-server.ts`
  (`buildServer(graph): McpServer`, registration only) and the wiring (adapter + stdio). This is
  the seam the whole lesson depends on — without it a test could not put a fake behind the port
  or an in-memory transport under the server. Behaviour unchanged: the 0014 probe still draws
  ids 1, 2, 5, 6, 3, 4; the 18 tests from 0014 are untouched and green.
- **The fake at the evidence port:** `FakeKnowledgeGraph(items, snapshot?, clock?)` — typed
  items in, no parse, records `queries`, matches on id and claim (no slug/title outside the
  export row). Its refusal to parse is the teaching point: lesson 0014's break experiment 1 is
  now a test — a well-typed `confirmed`-on-one-source item is served by the fake and refused
  by the server's output parse, measured text `Output validation error: Invalid structured
  content for tool search_evidence: items.0.provenance.confidence: confirmed needs at least two
  sources`.
- **Measured before taught** (`@modelcontextprotocol/client` 2.0.0 added to lab 10, exact pin;
  server 2.0.0, zod 4.4.3, vitest pinned from `^3.2.0` to `3.2.7`, Node 22.14.0): 32 tests in
  six files; in-memory suite 5 tests / 141 ms, 68 ms per connect, 7 ms per call; the one stdio
  test 1,130 ms; `pnpm client` connects in 864 ms and prints 3 items for `gate`, 0 for
  `kubernetes`, 504 bytes for `graph://evidence/MOD-001`. The stdio test spawns
  `process.execPath --import tsx src/server.ts` with `cwd` from `import.meta.url`, which works
  on Windows without `npx`; `transport.pid` is null after `close()`.
- **Recorded bundles:** `pnpm record` runs the real adapter (fixed clock) under a real client
  over `InMemoryTransport.createLinkedPair()` and writes three fixtures (`gate` → 3 items,
  `kubernetes` → 0, a recorded miss, `trace` with `limit: 1` → 1). `RecordedCallSchema` nests
  `EvidenceBundleSchema`, so the refinement runs at load: a `blog` source kind is refused at
  `result.items[0].provenance.sources[0].kind`, and MOD-003 hand-promoted to `confirmed` is
  refused with the two-sources message. Replay = fake built from the recording's items,
  snapshot and `assembledAt`; items equal, `assembledBy.adapter` differs and the test asserts
  the difference rather than hiding it.
- **Not registered, on purpose:** "scripted client" (alias on `mcp-client`), "recorded bundle"
  (ordinary English over the existing `fixture`), "guard" (ordinary English). Term count held
  at two.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2,
  PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged.
  Budget was hit by cutting, not compressing: first draft 2,216 words; removed the
  "second guard never fires" paragraph's duplicate, the measured-cost table row, two status
  rows, two classification items, one exercise step, and one "read this row twice" sentence
  (PARA-4). Quiz option spreads after balancing: Q1 7→2, Q2 7, Q3 3, Q4 6, correct option never
  the longest.
- **Recall debt paid:** the user's lesson 0014 say-it answers were in the repo as
  `learning-records/0017`, evaluated this session and appended. **Promoted to `demonstrated`
  (3):** [[provenance]], [[confidence]], [[derivation]]. **Held at `introduced`:**
  [[evidence-item]] (the lesson's meaning, one claim packaged with its provenance, was not
  stated), [[transport]] and [[json-rpc]] (0015's say-it question 2 is their next workout).
- Bookkeeping: ROADMAP row 0015 ✅ with the measured win named, 0016 flipped to ▶ and made
  firm (it closes the phase), Phase 2 header *3 of 4 shipped*; module graph synced (phase
  banner, N15/N16, EV node, S2 row, lesson-map lists); lab README rewritten for both lessons.
  Lab 10's uncommitted `evidence.ts` whitespace change (one trailing space in a comment)
  pre-dated this session and is left as found.

## Update 2026-09-30 — lesson 0016 shipped: evidence enters the loop; Phase 2 complete

Lesson 0016 (*Evidence Enters the Loop*) opens lab `11-evidence-in-the-loop` and closes Phase 2.
**1,999 words, 0 errors, 0 warnings** from `tools/lesson-lint.mjs`; the map note and the one new
term note also pass 0/0. **One new Technical Name** against a budget of six: `evidence-port` (registered as `evidence-source` and renamed on review, see below).
Zero em-dashes in prose, two diagrams, render-verified 3× in headless Edge (2 SVGs each run, no
"Syntax error" text; the `error-icon` matches in the DOM are mermaid's own injected CSS classes,
not failures).

- **The design decision of the session: the supervisor is handed text and a reference, never the
  evidence schema.** `runTask`'s new option is `pack?: AdmittedPack` = `{ text, queries,
  snapshot, assembledAt, ids }`. The pack schema, the port and the assembler live in lab 11
  (`src/context-pack.ts`), which imports lab 07 and lab 10; neither imports lab 11. The
  alternative — putting `ContextPackSchema` in `07-tool-loop/src` — would have made lab 07 import
  lab 10's `evidence.ts`, i.e. an earlier lab depending on a later one. The split also earns a
  real teaching line: the supervisor cannot query anything and never learns what a source kind or
  a confidence label is.
- **S2 is a parse with four rules, and the fourth was inherited rather than written.**
  `items.min(1)` is "no pack, no dispatch"; `assembledFrom.min(1)`; one snapshot per pack
  (refinement); each id once (refinement). The fourth is lesson 0014's `confirmed needs at least
  two sources`, which runs because `ContextPackSchema` nests `EvidenceItemSchema`. Both new
  refinements were proved load-bearing by relaxing them and watching exactly two tests go red,
  then restoring.
- **Where the pack enters, decided against two alternatives.** Not a tool result (evidence is
  input to planning, not an answer to a model request) and not a system prompt (the port carries
  no such field, and the wire body measured shows one `user` message). It renders in front of the
  operator's instruction in the first turn. Measured body: 1,005 bytes, `messages[0].role ==
  "user"`.
- **Measured before taught** (`@modelcontextprotocol/client` 2.0.0, server 2.0.0,
  `@anthropic-ai/sdk` 0.113.0, zod 4.4.3, vitest 3.2.7, Node 22.14.0): two queries return one
  item each from snapshot `dev-graph-2026-09-09`; the pack renders to 509 characters; the grounded
  job spends 494 tokens against the bare job's 236; input tokens per call are 162 then 248 against
  33 then 119. **Both differences are 129**, which is the finding — the pack is charged on every
  call, because the whole transcript is resent. A spec that names queries with no pack ends at
  `no_evidence` with 0 model calls and the fake recorded 0 calls. Each rule's refusal text and
  path were captured from `pnpm job d`.
- **Honest limit on the token number, disclosed in the lesson and the README:** the mock estimates
  `input_tokens` as `ceil(JSON.stringify(messages).length / 4)`, so 129 is the mock's arithmetic.
  The per-call repetition is the part that does not depend on the estimator.
- **Changes to lab 07 are additive, and exercise 08's 29 tests are the proof.** `task-spec.ts`
  gained `evidenceQueries` and `evidenceLimit`, both `.default([])`/`.default(5)`;
  `supervisor.ts` gained the option, the `AdmittedPack` type and the `no_evidence` outcome;
  `trace.ts` gained the `evidence_used` event and one enum value; `trace-story.ts` gained its
  case, which TypeScript demanded as soon as the union grew. With nothing wired, every earlier
  part runs unchanged.
- **The knowledge/trace separation is now an assertion, not a promise.** `evidence_used` carries
  queries, snapshot, ids and a character count. One test serializes the events and asserts that
  `MOD-004` is present and `Job supervisor loop is implemented` is absent. To read the claims back
  you take the ids and the snapshot to the graph.
- **TDD at the agreed seam.** `tests/context-pack.test.ts` was written before
  `src/context-pack.ts`. The red run was not captured before the implementation landed, so the red
  state was proved afterwards by relaxing the two new refinements (2 of 11 tests failed) and
  restoring. Recorded here rather than claimed as a clean red-green cycle.
- **Not registered, on purpose:** "pack" (ordinary English, and [[context-pack]] already carries
  the Technical Name), "grounded" and "bare" (ordinary English, used of the two runs), "assembler"
  (ordinary English for the function). Term count held at one.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Budget was hit
  by cutting: the first draft was 2,054 words, and the cuts were four over-long sentences split, a
  "six layers see the change" line, one status-table row's wording, the "Gathering is not
  admitting" flourish (also a SENT-5 warning), and "That last parse is not optional" (implied by
  the sentence after it). Nothing was compressed into denser prose.
- **Recall debt paid:** the user's lesson 0015 say-it answers were in the repo as
  `learning-records/0018`, evaluated this session and appended. Answers 2 and 3 are correct at
  mechanism level. Answer 1 misplaces two of the three guards: it adds the tool *input* guard,
  which guards the request and was not one of the three, and it merges the server's output parse
  with the client's schema check while concluding refinements are not to be relied on. The
  server's output parse *is* Zod and does run the refinement; only the middle guard is blind to
  it. **Promoted to `demonstrated` (2):** [[mcp-client]] and [[in-memory-transport]]. **Held at
  `introduced`:** [[transport]] (its two rules still unstated), [[json-rpc]] (id matching
  untouched), [[evidence-item]] (its meaning still not said back). Still held from earlier:
  [[json-lines]], [[default-deny]] — lesson 0016's classification exercise is the next workout for
  the second.
- **Ops notes:** `pnpm -r typecheck` green across all eleven packages. Lab 11 holds 21 tests in
  three files; lab 10's 32 and lab 08's 29 were re-run green this session, 82 in total. Lab 10's
  three uncommitted fixture files and lab 10's `evidence.ts` whitespace change pre-dated this
  session; the fixtures were left as found. Learning records are outside Article VIII's scope, so
  `0018` is not linted to the profile.
- Bookkeeping: ROADMAP row 0016 ✅ with the measured win named, Phase 2 header *complete, 4 of 4
  shipped*, Phase 2 exit criteria marked met, Phase 3 header *next up*; module graph synced (phase
  graph, N16 detail, the artifact graph's new Context Pack node, the S2 row, lesson-map lists).

### What the two-axis review caught, and what I did about it

- **Spec axis, the real defect: `evidenceQueries` was a demand and not an authority.** The
  supervisor gated only "the spec named queries and no pack arrived". It never compared the pack
  against the spec, so a pack assembled for other questions, or a pack handed to a spec that asked
  for none, was rendered into turn 1 and logged as evidence the job used. `packFault(spec, pack)`
  now answers one comparison for three faults: nothing arrived, the wrong questions were answered,
  or the spec asked for none. A pack that fails it is never rendered and never recorded, because
  the check runs before the transcript is built. **The new rule immediately failed one of my own
  tests**, which had assembled a two-query pack for a one-query spec. Fixed, plus two tests for the
  rule: 19 tests became 21. Part c now prints all three refusals, 0 model calls across them. The
  order-sensitivity is deliberate and recorded as untested in the map note, with break experiment 4
  aimed at it.
- **Spec axis: the mission callout had the direction backwards.** It read "What the job was shown
  goes to the knowledge graph", which describes a merge, against the guardrail it was meant to
  state. Now: the claims stay in the graph, and the trace keeps only the ids of the ones a job
  used.
- **Spec axis, partial: the status table cited the record's nine checks without its grade.** Row 4
  of `hermes-job-control-plane.md` grades Context-Pack Assembly **scaffolded**, which is the
  closest analogue to what the lab built. The status row now says "accepted in the record,
  scaffolded as a component" and cites row 4.
- **Standards axis, TERM-3: the course was overloading "source" three ways** — the port
  (`EvidenceSource`), `provenance.sources` from lesson 0014, and `PackSourceSchema`. The profile's
  answer to a self-inflicted overload is to rename, not to add a collision table, so: `EvidencePort`
  (which also matches `ApprovalPort` and `TracePort` in the same loop), `McpEvidenceAdapter` (after
  `JsonExportAdapter`), and `PackQuerySchema`. *Source* now means one thing in the course: who
  stands behind a claim. The term note moved to `wiki/terms/evidence-port.md`.
- **Standards axis, TERM-3 again: `wiki/terms/context-pack.md` still carried the 0006b meaning
  only** (8-step protocol, 9 checks), while the lesson defined a four-rule pack. One Technical Name,
  two meanings. The note now states one meaning at two scopes, with the record's scope and the
  lesson's scope as sections. Editing it put the file under Article VIII, and it failed the linter
  on inherited 0006b-era prose (4 em-dashes, a 48-word sentence, an ungloss S2). I repaired the
  mechanics without changing a single claim, rather than ship a file I had touched that fails the
  gate. Not a content retro-edit, and recorded here as the bounded decision it is.
- **Standards axis, Article III.4: `AdmittedPack` was named but never shown.** It is the session's
  central design decision and §4 asked the learner to name its fields. It now appears as a
  declaration beside its measured value. Code blocks sit outside the word count, so this cost
  nothing.
- **Standards axis, TERM-6: two metaphors.** "the pack rides in the first turn" → "goes into";
  "the graph still owns what it said" → "the graph keeps the claims".
- **Standards axis, smells, all fixed:** `main.ts` read the trace back by matching
  `'"kind":"reply"'` against raw lines, which is the skipped parse this course spends its length
  refusing — now `parseTrace`. `renderPack` and `packForDispatch` each carried their own
  unreachable fallback for `assembledFrom[0]`; one `packHeader` helper now holds it, with a comment
  saying why the compiler still needs it. Part d's hand-built candidates stay hand-built, because
  a typed builder cannot express three of the four faults, and a comment now says so.
- **Standards axis, judged and acted on:** SENT-2 in the mission callout (three statements in one
  sentence, split); SENT-3 passives ("the pack is charged again each time" → "every call pays for
  the pack again", "whether the job may be dispatched" → "whether the supervisor may dispatch the
  job"); PARA-5 (the token table stated four numbers and the finding sat in the paragraph below —
  the table gained a "the pack's own cost" row reading "129 then 129, so once per call", and the
  paragraph lost the restatement). SENT-8, found by hand rather than by the linter, which treats
  semicolons as a warning: one semicolon joined two independent clauses in the callout.
- **Declined, with reasons:** `@anthropic-ai/sdk` stays `^0.113.0` in lab 11's `package.json`,
  matching labs 07 and 08, with the exact version pinned in the README and the footer where
  Article IV.1 asks for it. Making lab 11 the one lab that pins it differently would be a
  workspace inconsistency for no gain.
- **Budget held through all of it:** 1,999 words. The fifth rule's paragraph and the `AdmittedPack`
  prose were paid for by cuts, not by compression: the S1/S2 parallel left the callout (it is
  already made in §2), "That placement has a price", "Five layers of the loop change", the
  restatement under the token table, and eight short trims. The lesson ends 0 errors, 0 warnings,
  diagrams re-verified 3× after the edits.

## Update 2026-10-05 — Phase 3 lessons defined (provisional ids 0017–0021)

ROADMAP's Phase 3 section goes from three bullets to a five-row table, same shape as Phases 0–2.
No lesson is authored; 0017 is marked ▶ and the rest ○. The why:

- **Hand-written graph before the framework.** The original three bullets put LangGraph.js in the
  second lesson. That would have had the learner meet checkpointing and interruption as framework
  features, which is the "SDK first" order Phase 0 refused. 0017–0019 build the graph as Zod-parsed
  data with a small interpreter, a file checkpoint, and a parked `awaiting_approval` node; 0020 then
  meets `StateGraph` the way 0003 met the client SDK, with a which-layer-moved table. Lab 13 holds
  the framework so lab 12 stays framework-free, the way lab 02 sat beside lab 01.
- **Five lessons, not three.** Each original bullet carried two or three wins ("port the loop;
  checkpointing, interruption, resume"), and Article II.4 is one win per lesson. The split is where
  the measurable wins fall: replay-proves-legal-path (0017), kill-and-resume from a checkpoint
  (0018), verdict from a second process (0019), same tests behind the port (0020), per-job graph
  from the spec (0021). 0018/0019 are the likeliest to merge and 0020 the likeliest to split; the
  table says so.
- **The approval queue lands in 0019.** Lesson 0010 shipped the H-approval as a blocking prompt and
  its status table deferred the browsable queue to Phase 3 (update 2026-08-20). A parked checkpoint
  at `awaiting_approval` is that queue, so the debt gets a row rather than staying in a note.
- **Checkpoint is not trace.** 0011 already resumes from the trace file by rebuilding the ledger.
  0018 adds a second resume path and must say what each recovers, or the learner will read the
  checkpoint as a trace copy and the three-graphs rule loses its edge. Recorded as a Phase guardrail
  in the header alongside "the graph holds no claims and no events", which 0017 turns into a test.
- **The Hermes lifecycle is graded, not assumed.** `hermes-job-control-plane.md` §4 offers a state
  set as a *proposed clarification* with no accepted enumeration. Phase 3's graph is built against
  it and labeled so under Article III.9; it does not ratify it.
- **Prerequisite added:** exact LangGraph.js version pinned and its checkpoint/interrupt surfaces
  verified against current docs in-session before 0020 is authored (Article IV.1–2). RESOURCES
  already lists the two LangGraph.js pages and the Mastra exclusion; nothing added there.
- Module graph not touched: no status flipped and the phase has not opened. Its Phase 3 detail is
  drawn when 0017 ships, per the sync duty in the note itself.

## Update 2026-10-06 — lesson 0017 shipped: thinking in state graphs; Phase 3 opens

Lesson 0017 (*Thinking in State Graphs*) opens lab `12-workflow-graph` and Phase 3.
**1,984 words, 0 errors, 2 warnings** from `tools/lesson-lint.mjs`; the map note and the three new
term notes pass 0/0. **Three new Technical Names** against a budget of six: `workflow-graph`,
`guard`, `terminal-node`. One em-dash, in the `<title>`. Two diagrams, render-verified 3× in
headless Edge (2 SVGs each run, no "Syntax error" text).

- **The design decision of the session: a guard is a name in the file and a function in code.**
  The graph file declares `guards: [...]` and an edge cites one by name; `src/guards.ts` holds a
  `GuardTable` keyed by those names; `walk` refuses, before reading any event, a graph that names
  a guard the table lacks. The alternative — expressions in the JSON (`"stop != wants_tool"`) —
  would have made the file a language and the parse an interpreter. The split also gives the
  lesson its Article III.3 line for free: the file is the signature, the table the implementation.
- **The graph is strict, and that is the "no claims, no events" test.** `z.strictObject` on six
  fields (name, nodes, start, terminal, guards, edges), every one a name or a list of names. A
  `claims` key or an `events` key fails at the root with `unrecognized_keys` before any
  refinement runs. One test reads `WorkflowGraphSchema.shape` and asserts the six keys. Four
  cross-field refinements: start declared, edges join declared nodes, guards declared, no edge
  out of a terminal.
- **Every guard reads the event being left.** The branch in `supervisor.ts` is decided by the
  reply's stop reason, the gate's decision, or the approval's verdict, and each of those is on
  the event that put the run in the node it is leaving. So the walker holds only the current
  node and no guard needs the spec, the ledger or the clock. A rule that needs those (the
  BEFORE-call ceiling check, max calls) is an unguarded edge today and is where 0018's
  interpreter state goes; the lesson says so in its status table.
- **Node names come from the trace, not from Hermes's proposal.** `nodeFor` maps the eight event
  kinds to `started`, `grounded`, `calling`, `replied`, `gating`, `awaiting_approval`,
  `tool_ran`, and `job_ended` to its outcome (six terminals). §4 of
  `hermes-job-control-plane.md` is a *proposed clarification* and is labeled so in the status
  table; the one accepted fact the graph already holds (gate rejection = typed refusal, no
  ledger row) is `no_evidence` at 0 model calls.
- **Measured before taught** (zod 4.4.3, vitest 3.2.7, Node 22.14.0): 13 nodes, 26 edges, 6
  guards from reading the supervisor. Six recordings (lab 07's four, lab 11's two) are legal and
  complete, 0 model calls, and together take **10 of 26 edges**. The tests walk four more through
  the real supervisor against `FakeModelGateway`: held tool approved, held tool with no channel,
  spec with queries and no pack, throttled provider. Twelve edges remain drawn and unwalked, and
  the README's break experiment 3 shows the price of a graph that only describes: an added edge
  `calling > grounded` is not caught by replay.
- **TDD at the agreed seam, red captured this time.** Three test files were written first and the
  red run was recorded (three files fail to load, no source). Implementation went green on the
  first run, so two rules were then proved load-bearing by mutation: guards ignored → 2 tests
  fail; terminal rule removed → 1 fails; restored → 32 green.
- **Not registered, on purpose:** "walker" (ordinary English for the function that walks a trace
  along the graph, named by its code identifier `walk` where it matters), "node" and "edge"
  (ordinary graph vocabulary; the collision table covers `node` against `KnowledgeGraph.node`),
  "legal path" (ordinary English). The collision table is the lesson's one Article III.5 table:
  knowledge graph / workflow graph / node-the-state / `node(id)`.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The two
  remaining warnings: the title's "Thinking" (SENT-5 on a title) and one SENT-6 false positive.
  Budget was hit by cutting: the first draft was 2,124 words, and the cuts were a
  seven-sentence paragraph reduced to four, the `graph_health` row of the collision table, the
  "one test reads six keys" sentence (kept in this note and the README), the 0018 pointer in the
  guards paragraph, the compression's fifth sentence folded into its second, and (after review
  added a signature table) the event table's third column and the list of the four in-process
  runs. Nothing was compressed into denser prose.
- **Lab 11's supervisor is unchanged.** Lab 12 imports lab 07's trace, supervisor and fake; it
  adds no field and no event. Exercise 08's 29 and exercise 11's 21 re-run green, 82 with lab
  12's 32; `pnpm -r typecheck` passes across all twelve packages.
- **Recall debt:** lesson 0016's say-it answers are not in the repo as a learning record yet.
  Collect them with lesson 0018's lab, per Article V.3. No promotions this session.
- Bookkeeping: ROADMAP row 0017 ✅ with the measured win named, 0018 ▶, Phase 3 header *underway,
  1 of 5*; module graph synced (phase node, new Phase 3 detail section, the artifact graph's
  workflow-graph node now fed by the trace, the S3 row, lesson-map list).

### What the two-axis review caught, and what I did about it

- **Standards axis, the real defect: "holds nothing but the current node" was false.** `walk`
  also accumulates `path` and `edgesTaken`. The claim appeared in §3, diagram 2, the
  compression, the map note and the walker's header comment. All five now say "holds no event",
  which is the claim that matters (the walker reads two records and keeps neither).
- **Standards: "the three records" was `the three graphs` renamed.** Coined in the mission
  callout and the `workflow-graph` term note; both now name the knowledge graph, the workflow
  graph and the trace outright.
- **Standards: "Lesson 0011 gave the trace eight event kinds."** 0011 gave seven, 0016 added
  `evidence_used`. Now "The trace has eight event kinds". The spec axis found the mirror error in
  the ROADMAP header I had written the day before ("a seven-kind trace"); fixed to eight.
- **Standards, Article III.3:** `walk(graph, guards, events)` had a type-and-value pairing but no
  signature table. Added a four-row part / meaning / at-run-time table, paid for by cutting the
  event table's third column and the list of the four in-process runs (now "listed in the
  README"). Lesson ends at 1,984 words.
- **Standards, lab:** the `Guard` type took an `entering` event no guard read (speculative
  generality) — removed. `RECORDINGS` and `readRecording` were duplicated between `main.ts` and
  the recorded-runs test — extracted to `src/recordings.ts`, with `GROUNDED_RECORDING` replacing
  the `RECORDINGS[4]` index. The three edge-rule `error` callbacks shared one shape — one
  `edgeRule` helper. `tests/helpers.ts` copied lab 11's `spec` while the tsconfig comment said
  nothing is copied — now a re-export. `workflow-graph.ts`'s header named `walker.ts` as where
  guard functions live; it is `guards.ts`. 32 tests still green after each change.
- **Standards, footer disclosure (Article IV.3):** the lesson's refusal cells drop the
  `[custom]` / `(root): [unrecognized_keys]` prefixes the README quotes verbatim; the footer now
  says so. Four passives with a known actor rewritten.
- **Spec axis: nothing missing against the row.** It verified 32 tests, the 13/26/6 counts, the
  six recordings, 10 of 26, line-3 refusal and an untouched supervisor by running them. It noted
  the walker also replays lab 07's four recordings where the row said "lab 11's"; the row text
  was widened to say so, since the 10-of-26 figure depends on all six. Its word-count nit
  (1,987 vs the note's 1,988) is moot after the review edits; the number above is the final run.
- **Not done, recorded:** the Article II.2 "spine thread" name in the mission callout. The thread
  names in `course-spine.md` ("the six responsibilities", "the boundary rule", "the three
  graphs") are themselves unregistered phrases, and one is a banned coinage. 0016 omitted them
  for the same reason. Flagged for the spine note, not fixed in the lesson. "walker" is kept as
  ordinary English for the function; the reviewer called it borderline.

## Update 2026-10-07 — lesson 0018 shipped: the loop walks the graph; Phase 3 is 2 of 5

Lesson 0018 (*The Loop Walks the Graph*) continues lab `12-workflow-graph` with parts d to f.
**1,997 words, 0 errors, 1 warning** from `tools/lesson-lint.mjs` (a SENT-6 false positive inside
a quiz option); the map note and the three new term notes pass 0 errors. **Three new Technical
Names** against a budget of six: `node-handler`, `graph-interpreter`, `checkpoint`. One em-dash,
in the `<title>`. Two diagrams, render-verified 3× in headless Edge (2 SVGs each run, no "Syntax
error" text).

- **The design decision of the session: handlers name a node, the interpreter makes the move.**
  `runGraph<S, C>(graph, guards, handlers, from, ctx)` is generic and knows nothing about jobs. A
  `NodeHandler` returns `{ to, state, event }`; the interpreter calls `findOpenEdge` (extracted
  from the walker so both ask the same question of the same graph), refuses with a typed
  `Refusal` if none opens, else writes a checkpoint `{ job, step, node, state }` and moves.
  Terminal nodes have no handler: `startJob`/`resumeJob` in `handlers.ts` write `job_ended` with
  `outcome = node name` (the walker's `nodeFor` read backwards) and build the `JobReport`.
- **The checkpoint names the node entered NEXT, written after the step.** So a resume runs that
  node's handler and nothing is replayed twice. Consequence worth recording: a handler that
  records its event and then crashes (`calling`, by design — `call_started` before the I/O so a
  crash leaves evidence, lesson 0011's rule) leaves an event the checkpoint never saw. Resumed
  into the same trace file, the record holds `call_started` twice and the walker refuses it at
  line 7, `no edge calling > calling`. I kept that as a measured finding rather than "fixing" it:
  the refusal is the diagnosis (a call went out and never came back), and papering over it would
  need either a resume event in the trace vocabulary (lab 07 unchanged — regression rule) or a
  checkpoint written mid-handler (then a checkpoint holds an event). Disclosed in the footer, the
  map note, and the README.
- **The BEFORE-call checks (cap, then ceiling) live in one helper, `nextCall`, called from three
  handlers** (`started`, `grounded`, `tool_ran`), because the graph draws them as three nodes'
  out-edges. This is where 0017's note said the interpreter's state would go, and it did: the
  checks read `state.modelCalls` and `state.tokensSpent`, not the clock.
- **`JobState` is a Zod schema, not an interface**, because a checkpoint is read back from disk.
  Fields: transcript (a `Turn` schema, three arms), ledger, toolRuns, alerts, evidenceIds, plus
  the in-between values the supervisor kept on the stack: `reply` (received, not booked),
  `pending` (asked, not answered), `results` (answered, not sent), `gate`, `verdict`, `exit`.
  Not in it: the timer, the controller, the in-flight call — `armBounds` in `handlers.ts` arms a
  fresh one per process, as 0011's resume restarted the clock.
- **Measured before taught** (zod 4.4.3, vitest 3.2.7, Node 22.14.0): nine scenarios through
  `runTask` and `startJob` give `toEqual` reports and `at`-stripped-equal events (one tool call,
  held/approved, held/no channel, grounded, no evidence, throttled, call cap, ceiling mid-call,
  deadline mid-call — the last two via a test-local `SlowFakeGateway` that reports progress and
  waits for the abort, so the in-flight bounds are measured without the mock). Edge
  `tool_ran > calling` removed → `{ no_edge, step 5 }`, 1 of 2 scripted calls, last checkpoint
  step 4. Two kills: during the approval wait (approver throws) the checkpoint resume lands at 2
  calls / 80 tokens vs the trace resume's 3 / 110, continuing the same trace file which walks
  legal and complete; inside call 2 (script exhausted) both land, 2 vs 3 calls, 80 tokens each,
  and neither knows the dead call's cost. grep counts for the lesson's claim: `supervisor.ts` 2
  `for`, 3 `continue`, 15 `return report(`; `handlers.ts` 0, 0, 27 node-naming returns (the `if`s
  that classify a failure remain and can only name a node — the lesson says so).
- **TDD at the agreed seams, red captured.** Three test files written first (checkpoint parse,
  interpreter with toy handlers on the small graph, graph-run against the supervisor); red run
  recorded (three files fail to load). Implementation went 54/57 green first run; the three
  failures were test-side (a spec override that broke `maxTokens <= costCeilingTokens`, and two
  toy handler tables missing a node the up-front wiring check requires — I kept the check and
  fixed the tests). Mutation: edge check skipped → 4 fail; checkpoint save removed → 7 fail;
  restored → 57 green. 107 across labs 08/11/12; `pnpm -r typecheck` passes on twelve packages.
- **Not registered, on purpose:** "step" (ordinary; the collision table separates the scenario
  step from the interpreter's), "refusal" (the course's ordinary word since 0005), "handler"
  alone (the Technical Name is `node handler`; "handler" is its registered alias). The collision
  table is one Article III.5 table: state-the-node / `JobState`, scenario step / interpreter
  step.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Budget was
  hit by cutting, in three passes from 2,216 words: the nine-scenario table became one paragraph
  (the table lives in the README), the collision table lost its two "resume" rows, the footer was
  split and shortened, and several `data-why` feedbacks were tightened. One PARA-4 catch on my
  own draft: "This lesson moves…" → "Here each moment's work becomes…".
- **Lab 07's supervisor is unchanged** and is the oracle the handlers are measured against. The
  lesson's status table says so, and the README's regression line too.
- **Recall debt:** lessons 0016 and 0017's say-it answers are still not in the repo as learning
  records. Collect them with lesson 0019's lab, per Article V.3. No promotions this session.
- Bookkeeping: ROADMAP row 0018 ✅ with the measured win, 0019 ▶, Phase 3 header *2 of 5*;
  module graph synced (phase node, Q18 ✅ / Q19 ▶, the artifact graph's workflow-graph node, the
  S3 row, lesson-map list); README restructured as two lessons' sections.

### What the two-axis review caught, and what I did about it

- **Standards, the real defect: "the supervisor's bodies, moved" hid one behaviour change.**
  `raceBounds` in the handlers has a rejection arm; the supervisor's `void decision.then(...)`
  has none, so an approver that throws would hang the supervisor's wait and nothing in part f
  would work against it. Fixed by disclosure, not by reverting: the function's comment names it,
  the lesson's footer and status table say "one change in the footer", the map note and README
  say which line. Article IV.3.
- **Standards: `checkpoints/audit-atlas.json` was a run artifact about to be committed.** Lab 12
  now has a `.gitignore` for `checkpoints/`; the README says it is written and read back in the
  same run. The recordings in lab 07's `traces/` stay committed because the walker replays them.
- **Standards: "27 places name a node" counted the helpers' own calls.** 23 handler returns
  through three helpers; term note, map note and README now say so (the lesson never quoted 27).
- **Standards, Duplicated Code:** `wantsTool`/`done` were declared three times (main.ts and two
  test files). Extracted to `src/scripted-replies.ts`. `memoryTrace` in main.ts still duplicates
  `tests/helpers.collector` because `src` does not import from `tests`; left as is.
- **Standards, Primitive Obsession:** `outcome.node as JobReport["outcome"]` became `asOutcome`,
  which checks the terminal name against the six outcomes and throws a wiring error otherwise.
- **Standards, PARA-4:** "Two words now carry two meanings each across the course." deleted; the
  collision table stands on its own.
- **Standards, TERM-3, needs the user's decision:** "step" (scenario step / interpreter step)
  and "state" (a node / `JobState`) are overloads the course created itself, which TERM-3 says a
  collision table does not excuse. "state" was already 0017's word for a node, and `JobState` is
  a `<code>` identifier; "step" is the ordinary word for one handler run and the scenario's own
  word. I kept both with the collision table and did not rename. Flagged here for the user.
- **Spec: "killed" is a thrown error inside one process**, with the checkpoint read back from disk
  and the trace continued in memory. Disclosed in the footer and README; a resume from a separate
  process is 0019's measured claim.
- **Spec: "what neither can recover" named only the dead call's cost.** Added the row "a tool that
  already ran: runs again / runs again" to the comparison table, paid for by cuts elsewhere.
- **Spec: the module graph's S7 row had put the checkpoint "beside the trace".** Reworded: the
  checkpoint is a separate record under S3, not part of the trace. The Phase 3 guardrail stands.
- **Spec: Article V.1 equal-length options.** Q3's first two options were 19 and 14 words;
  rebalanced to 16 and 16.
- **Spec, noted and kept:** the checkpoint holds the node entered *next*, not the ROADMAP's
  "current node"; the lesson defines it that way and the reason (nothing replays twice) is in
  this note. The `guards` override on `startJob` and the generic `runGraph<S, C>` are beyond "a
  small interpreter"; the override is what the guard-refusal test uses, and the generic is what
  keeps `interpreter.ts` free of job vocabulary.
- After the review edits the lesson is back under budget (see the final lint line in the
  commit); 57 tests still green.

## Update 2026-10-13 — lesson 0019 shipped: interruption is a state; Phase 3 is 3 of 5

Lesson 0019 (*Interruption Is a State*) continues lab `12-workflow-graph` with parts g to j.
**1,991 words, 0 errors, 0 warnings** from `tools/lesson-lint.mjs` after the review edits below; the map note and the two term notes pass 0 errors. **Two new Technical Names** against
a budget of six: `parked-run`, `approval-queue`. Zero em-dashes in the body, one in the `<title>`.
One diagram, render-verified in headless Edge (1 SVG, no "Syntax error" text).

- **The design decision of the session: a park is a second handler answer, not a new node.**
  `Step<S>` is now `Move<S> | Park`, with `Park = { park: true }`. The interpreter returns
  `{ ok: false, kind: "parked", step, node, state }` and writes nothing: no edge asked, no event,
  no checkpoint, because the one written after the previous step already names this node. The
  graph file and the six guards are untouched, which is the lesson's title: the interruption is
  the run standing at an existing node with no process behind it. I considered `ok: true` with a
  `parked` flag and rejected it, because every 0018 test reads `result.report` after `!result.ok`
  and would stop compiling. `ok` now means "a report exists"; the lesson says so in one line.
- **The verdict is state first, event later.** `answerParked` writes `"approved"`/`"denied"` into
  the checkpoint's `state.verdict` and nothing else; the handler that runs on resume reads it and
  records the `approval` event. So the trace reads as it did in-process, and the walker's path is
  0018's. The alternative, a separate verdict file passed as a one-shot approver, would have made
  the checkpoint a second-class record. The handler's branch order is: verdict in state →
  in-process approver → park → default deny. The default deny of 0010 stands when `park` is not
  set, so 0018's "held tool with nobody to ask" scenario is unchanged (that was the regression
  risk, and the test for it never moved).
- **The queue is a filter, not a file.** `parkedJobs` keeps checkpoints at `awaiting_approval`
  with `verdict === null`. Part h reads the whole directory through `admitCheckpoint` and lists
  refused files rather than hiding them. The "`--no-writeback` jobs never visit the node" claim
  from the roadmap row is measured as: the same audit with nothing in `approvalRequired`, run
  under the same `park: true` wiring, lands at step 7 and leaves no checkpoint at the node. The
  reason is the guard: `gate_held` never opens because the gate never says hold. The edge still
  exists in the file; removing it per job is 0021's claim, labelled planned.
- **Measured across four real processes** (zod 4.4.3, vitest 3.2.7, Node 22.14.0): g parks at
  step 4 after 1 of 2 scripted calls; h lists 1 of 2 files; j before any answer parks again and
  writes nothing; i writes the verdict and the trace file is untouched; j lands at 2 calls / 80
  tokens, 0018's in-process numbers, with one nine-line trace file that walks legal and complete.
  The `at` gap between the `gate` and `approval` lines was 18,819 ms. A second `pnpm job i` after
  landing refuses: "the job stands at landed, not at awaiting_approval". The lab's trace sink for
  this is new in `main.ts`: it appends and does not truncate on open, unlike lab 07's, because the
  resume continues the first process's file. `traces/` joined `checkpoints/` in the lab's
  `.gitignore`.
- **TDD at three seams, red captured:** `park.test.ts` (toy handlers on the small graph),
  `queue.test.ts` (both pure functions), `parked-run.test.ts` (the audit through a JSON round trip
  standing in for the file). Red run: three files fail to load. Green on first implementation
  run, 74/74. Mutation: park check replaced by a throw → 8 fail; verdict-in-state branch disabled
  → 2 fail; restored → 74. 124 across labs 08/11/12; `pnpm -r typecheck` passes on twelve
  packages.
- **Not registered, on purpose:** "park" as a verb (ordinary English; the Technical Name is
  `parked run`, with `park` and `parked` as aliases), "verdict" (the state field and the event
  field since 0010; the three-row term table separates hold / park / verdict without calling it
  a collision, because they are three words). "process" is ordinary.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye (two passives with a
  known actor rewritten: "is written back" → "written back over the file" is in a table cell and
  kept; "is refused" kept where the refuser is the function just named). SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The 20-word
  lab-instruction limit judged: the longest exercise step is 12 words. Budget was met without a
  cutting pass; the first draft came in at 1,956 and the review edits took it to 1,991.
- **Recall debt, unchanged and growing:** lessons 0016, 0017 and 0018's say-it answers are not in
  the repo as learning records. This session ran autonomously with no user in the chat, so none
  were collected. Collect with lesson 0020's lab, per Article V.3. No promotions this session.
- **Flagged, not fixed:** the Article II.2 "spine thread" name is still omitted from the mission
  callout, as in 0016 to 0018, for the reason recorded on 2026-10-06. The 0018 note's TERM-3 flag
  on "step" and "state" still awaits the user.
- Bookkeeping: ROADMAP row 0019 ✅ with the measured win, 0020 ▶, Phase 3 header *3 of 5*;
  module graph synced (phase node, Q19 ✅ / Q20 ▶, the workflow-graph artifact node, the S3 and
  S5 rows, lesson-map list); README gains a lesson 0019 section with parts g to j, the measured
  outputs, four break experiments and the not-done list.

### What the two-axis review caught, and what I did about it

- **Standards, SENT-3:** the park/move table was all passive with a known actor ("An edge is
  asked for"). Rewritten with the interpreter and the handler as subjects; two more passives in
  prose rewritten the same way.
- **Standards, Article III.4:** the runtime value beside `Step<S>` was a `Parked<S>`, whose
  declaration never appeared. Added to the code block.
- **Standards, TERM-3 "answer":** the handler's "second answer" (park) and the operator's answer
  (verdict) shared a word, and `queue.ts` exports `type Answer`. Prose now says a handler returns
  a park instead of a move, and "answer" is the operator's alone. The code name stays.
- **Standards, BAN-7:** the closing of §3 ("What changed is that…") cut to a plain statement.
- **Standards, TERM-1 "walker":** flagged as unregistered. Kept, as 0018's note recorded: the
  course's ordinary word for the function in `walker.ts` since 0017. Still borderline; the user's
  call.
- **Standards, lab smells:** `Verdict` re-declared a subset of the state's enum → now derived with
  `Exclude<NonNullable<JobState["verdict"]>, "no_channel">`; a redundant `as Verdict` after a
  narrowing guard removed; the two result-printing cascades in parts G and J became one
  `describe(result)`; the test helper `at` renamed `checkpointAt`.
- **Spec, the real catch: the "`--no-writeback` job" was substituted without saying so.** Lab 07's
  spec has no writeback flag, so the measured job that never visits the node is a spec with an
  empty `approvalRequired`. Now stated in the footer, the map note and the README, not only
  reworded in the roadmap row. The mission callout no longer calls the held call a "writeback"
  call; the held tool is the read-only `graph_health`.
- **Spec, Article V.1:** the correct option was the longest in Q1 to Q3. Rebalanced; measured
  after: Q1 84 of max 86 chars, Q2 92 tied with 92, Q3 88 of max 90, Q4 79 tied.
- **Spec, an overclaim:** "crosses the same strict parse on its way back to disk" was true on the
  read-back only; part i writes the typed value unparsed. Prose now says the resume reads it back
  through the same boundary.
- **Spec, the gap figure:** the reviewer's run gave 8,757 ms against my 18,819. Both are the
  operator's time, not the code's; lesson, map note and README now say so and quote both.
- **Spec, stale text:** "six runnable parts" in the README table and "Six parts" in `main.ts`'s
  header → ten.
- Two PARA-1 breaks from the added disclosure sentences fixed by splitting paragraphs. After the
  review edits: 5 course files at 0 errors / 0 warnings, 74 tests green, parts g to j re-run with
  the same outputs, 1 SVG rendered.

## Update 2026-10-22 — lesson 0020 shipped: LangGraph.js, evaluated; Phase 3 is 4 of 5

Lesson 0020 (*LangGraph.js, Evaluated*) opens lab `13-graph-orchestration`.
**1,994 words, 0 errors, 0 warnings** from `tools/lesson-lint.mjs`; the map note and the three term
notes pass 0 errors (one SENT-6 warning on the map note, judged a false positive). **Three new
Technical Names** against a budget of six: `conditional-edge`, `checkpointer`, `thread`. Zero
em-dashes in the body, one in the `<title>`. Two diagrams, render-verified 3× in headless Edge (2
SVGs each run, no "Syntax error" text).

- **Prerequisite met (ROADMAP Phase 3):** `@langchain/langgraph` pinned exact at 1.4.21 (published
  2026-10-07, two weeks before authoring; 1.5.x is ten days old and was not taken) and its peer
  `@langchain/core` at 1.2.17. Checkpoint and interrupt surfaces verified three ways: the Context7
  docs for the interrupts and graph API pages, the installed `.d.ts` (`interrupt<I, R = any>`, the
  two `addConditionalEdges` overloads), and `dist/interrupt.js` (no checkpointer → `GraphValueError
  "No checkpointer set"`; a Zod `responseSchema` parses the resume value).
- **The design decision of the session: the port is `typeof Lab12.runGraph`, and the swap is a
  test-runner plugin.** The runner is declared with lab 12's own type, so the compiler holds it to
  the signature. `vitest.config.ts` has a `resolveId` plugin that hands any importer of lab 12's
  `interpreter.ts` the runner instead, and includes lab 12's test files. That reaches lab 12's
  tests and lab 12's `handlers.ts` (which `startJob` drives through), so the 74 tests run byte for
  byte. A green run proves nothing if the swap failed, so `tests/port.test.ts` checks the imported
  module's identity and a run counter. The alternatives were parameterising lab 12's tests (they
  would no longer be "unchanged") or copying them (two suites free to drift).
- **How lab 12 maps onto the framework.** Framework state is two fields, `at` (Position) and
  `wanted` (the move asked for). One framework node per lab 12 node, same name. One conditional edge
  per non-terminal node: its router calls lab 12's `findOpenEdge`; its targets are the file's edges
  plus `END`. The move is made by the node the router picks, on arrival (step + 1, save through lab
  12's port), so a refused move saves nothing. A router cannot write state, so the runner names a
  refusal by asking `findOpenEdge` again after the run; disclosed. A park calls
  `interrupt(position)`, which forces a checkpointer even under the port: each `runGraph` call gets
  a fresh `MemorySaver` and a random thread nobody continues. `recursionLimit` raised to 10,000
  because lab 12 has no step limit; the framework's default 25 is measured as a new rule.
- **The evaluation's finding, which 0021 inherits: under the port, only traversal moved.** The
  roadmap row expected "traversal, checkpoint storage, the resume protocol" absorbed. Measured:
  traversal moved; the guards did not (the router asks Hermes); checkpoint storage and resume
  stayed Hermes's under the port. They move only under the framework's own resume
  (`Command({ resume })` on the same thread), and then the verdict lives in the framework's thread
  while lab 12's queue reads lab 12's files: two records say the job waits. The lesson states this
  rather than claiming the roadmap's list.
- **Measured before taught** (versions above, zod 4.4.3, vitest 3.2.7, Node 22.14.0): 83 tests in
  lab 13 (lab 12's 74 + 9). 30 of lab 12's 74 reach `runGraph` (interpreter 7, park 3, graph-run 13,
  parked-run 7). Part a: landed 2 calls / 80 tokens, 7 lab 12 checkpoints vs 10 framework ones.
  Part b: parks at step 4 after 1 call; framework `next` = `["awaiting_approval"]` and lab 12's
  queue lists the job; `Command` resume in a fresh context lands at 2 / 80 with a nine-line legal
  and complete trace; lab 12 steps 1, 2, 3, 4, 4, 5, 6, 7, 8 (the paused node restarts from its
  first line, as the docs say); 11 framework checkpoints. Part c: `"maybe"` refused with
  `invalid_value`, trace unchanged, thread still waiting. A 40-step toy loop lands through the
  runner and throws `GraphRecursionError` at 25. A router naming a target outside its list throws
  "Branch condition returned unknown or null destination" (checked in a throwaway test).
- **TDD at three seams, red captured:** `port.test.ts`, `native-resume.test.ts`, `bound.test.ts`
  written first. Red run: 7 files failed to load (lab 12's four that reach the interpreter, lab
  13's three), and the error already named the redirected path, so the plugin worked before the
  runner existed. Green on the first implementation run, 82/82. One test added after: a resume sent
  to the wrong thread failed deep in the framework with `TypeError ... reading 'node'` (found while
  verifying a README break experiment); now `resume` refuses a thread with nothing paused. 83.
- **Mutation, and a measurement error caught.** The first mutation pass stacked: the backup went to
  `/tmp` and the restore read `../`, so three mutations accumulated and the "plugin off" run
  reported 6 failures. Re-run cleanly with a verified restore: router question removed → 2 fail;
  arrival save removed → 14; pause bypassed → 13; plugin off → 2 (the port tests; lab 12's 74 pass
  on lab 12's interpreter). The lesson, map note and README carry the clean numbers.
- **Lab 12 changed, by extraction only:** `handlers.ts` exports `jobContext` and `finishJob`,
  split out of the private `drive`, so lab 13's thread wiring builds the same context and report
  without copying them. `Bounds` exported for the type. Lab 12's 74 re-run green after the split;
  exercise 08's 29 and exercise 11's 21 green; `pnpm -r typecheck` passes on thirteen packages.
- **Not registered, on purpose:** "router" (ordinary English for the function a conditional edge
  calls, and an alias in the `conditional-edge` note), "LangGraph.js" (a library's name),
  "framework" (ordinary). The collision table is one Article III.5 table with two rows: node,
  checkpoint. "state" was left out of it; the prose says the framework's state wraps `JobState`.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. The 20-word
  lab-instruction limit judged: the longest exercise step is 12 words. Budget was hit by cutting
  from 2,125 words: the fifth classification item, the lifecycle status row, the sentence above the
  collision table, the mission callout's pointer to 0021 (kept in the footer), and duplicated
  explanations of the 44 untouched tests and of part c. The compression went from five sentences
  to four, because the linter counts the lead sentence.
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0019 are still not in
  the repo as learning records. This session had no learner answers in the chat. Collect with
  lesson 0021's lab, per Article V.3. No promotions this session.
- **Flagged, not fixed:** the Article II.2 thread name is still omitted from the mission callout, as
  in 0016 to 0019. The 0018 TERM-3 flag on "step" and "state" still awaits the user; this lesson
  adds a framework sense of "checkpoint" and handles it in the collision table.
- Bookkeeping: ROADMAP row 0020 ✅ with the measured win, 0021 ▶, Phase 3 header *4 of 5*; module
  graph synced (phase node, Q20 ✅ / Q21 ▶, the workflow-graph artifact node, the S3 row,
  lesson-map list). Lab 13's README has the measured outputs, five break experiments and the
  not-done list.

### What the two-axis review caught, and what I did about it

- **Standards, Article V.1, the real defect:** the correct quiz option was the shortest in three of
  four questions on the reviewer's count, and Q2's was the only one carrying `<code>`. Rebalanced
  (no correct option is now the longest or the only one with `<code>`; Q2's distractor names
  `addConditionalEdges`). My earlier length check stripped tags and missed the format clue.
- **Standards, Article I.4:** lab 13's `.gitignore` carried lab 12's comment about parts c and d
  writing `checkpoints/`. Lab 13 writes nothing to disk, so the file is deleted rather than
  reworded.
- **Standards, PARA-4:** the mission callout opened "This lesson runs…". Now the scenario step is
  the subject. (0019 has the same opening; not retro-edited.)
- **Standards, lab:** `handlers.ts`'s new comment named the runner as `jobContext`'s consumer; it is
  `job-thread.ts`. The `Bounds` export was unneeded and is reverted. `wire`'s inline return type
  became `ThreadWiring`. `main.ts`'s `describe` (shadowing the vitest name) became `summarize`.
- **Standards, kept and judged:** the refusal shape rebuilt in `outcome()` (a shared helper would
  mean another lab 12 export for one caller); `waitingAt` passing `undefined as never` as a context
  (commented: `next` reads the saver only); `ENGINE` and the run counter as test hooks (they are
  the swap's proof); "router" as ordinary English with an alias in the term note; the status table
  in §4, as in 0019; `Command`'s value shown only as a call. The spine-thread omission stands,
  flagged as before.
- **Spec, a wrong number:** the ROADMAP row's "207 across labs 08/11/12/13" counted lab 12's 74
  twice. Now "133 distinct tests … lab 12's 74 run on both engines".
- **Spec, a contradiction:** the README said nothing is copied from lab 12, and its mapping table
  said the wiring checks are copied. The intro now names that one repetition and why.
- **Spec, two undisclosed runtime facts:** under `Command` the paused handler runs three times
  (park, park again as the node restarts, then with the answer), and a refusal re-runs the guards,
  safe only because they are pure. Both now in the lesson footer, the map note, the README's
  not-done list and the runner's comments. The lesson paid 13 words for this by dropping two footer
  sentences already carried by the README (the `.d.ts` reading, the fake gateway). Final: 1,998
  words, 0 errors, 0 warnings.
- **Spec, confirmed and kept:** only traversal moved under the port, which the row's wording
  overclaimed and the lesson, row and this note now state; `bound.test.ts` is small extra scope
  that measures a which-layer row.

## Update 2026-10-30 — lesson 0021 shipped: the spec decides the graph; ADR 0001; Phase 3 complete

Lesson 0021 (*The Spec Decides the Graph*) continues lab `13-graph-orchestration` and closes Phase 3.
**1,943 words, 0 errors, 0 warnings** from `tools/lesson-lint.mjs`; the map note, both term notes and
the module graph pass 0 errors (one SENT-6 warning on the ADR term note, "records one design
decision", judged a verb phrase). **Two new Technical Names** against a budget of six: `job-graph`,
`architecture-decision-record`. One em-dash, in the `<title>`. Two diagrams, render-verified 3× in
headless Edge (2 SVGs each run, no "Syntax error" text, both removed nodes carry the dashed `cut`
class).

- **Three decisions, all the user's, taken before writing:**
  - **Scope: one lesson, decision in an ADR.** The row carried two wins (the per-job graph, and the
    adopt / wrap / skip decision). Offered the split into 0021 + 0022; the user chose one lesson with
    the full argument in a decision record and a short §4 (about 240 words) in the lesson.
  - **Title: "The Spec Decides the Graph", not "The Workflow Graph Is Policy".** ste-profile TERM-3
    names "a whole rule set drawn as a graph" as one of the three meanings of *policy* to rename. The
    lesson does not use the word. Also avoided: *derive*, because `wiki/terms/derivation.md` already
    registers *derivation* for provenance (TERM-3); the code says `graphForSpec`, the prose says
    "build" and "remove".
  - **ADR verdict: skip, keep the port** (`docs/adr/0001-skip-langgraph-js-keep-the-port.md`, the
    repo's first `docs/adr/` file). Offered with the 0020 measurements; the user picked the
    recommended option. The record is a course decision, numbered separately from Hermes OS's
    ADR-0001..0021; the term note says so.
- **The design decision of the session: three removal rules, each a fact about lab 12's handlers.**
  Empty `approvalRequired` → no `awaiting_approval` (the gate answers `hold` only for a listed tool);
  empty `evidenceQueries` → no `grounded` (only a pack matching the queries enters it); listed
  `evidenceQueries` → no edge `started > calling` (S2's "no pack, no dispatch" becomes a missing
  edge). Nothing is removed for an empty `allowedTools`, because the model's reply may name a tool
  the spec never offered and the gate must refuse it; `no_evidence` always stays, because a stray
  pack still ends there. The result is re-admitted through `admitWorkflowGraph`, so a job graph is
  still names only (the "no claims, no events" guardrail holds by the same parse). Guards no
  remaining edge cites are dropped.
- **`--no-writeback` is an empty `approvalRequired`.** Lab 07's TaskSpec has no writeback flag (lab
  12's README already said so). The Hermes record's line "awaiting_approval only on paths that
  mutate; --no-writeback jobs skip it" (`hermes-job-control-plane.md` §4) is a proposed
  clarification and is labelled so in the status table. The row's "permission levels" reduce to the
  one level that changes edges, `hold`; the lesson says why `not_permitted` and `auto` change none.
- **Measured before taught** (`@langchain/langgraph` 1.4.21, `@langchain/core` 1.2.17, zod 4.4.3,
  vitest 3.2.7, Node 22.14.0): full graph 13 nodes / 26 edges / 6 guards; audit 11 / 17 / 3; held
  12 / 22 / 6; grounded 12 / 20 / 3. A held spec on the audit's job graph: `no_edge gating >
  awaiting_approval` at step 4, 1 of 2 scripted calls, 4 trace lines, last checkpoint at `gating`. A
  pack-less run on the evidence job's graph: `no_edge started > calling` at step 1, 0 calls. Both on
  lab 12's interpreter (`pnpm job e`, tsx has no swap) and on LangGraph.js (`pnpm test`, through
  0020's plugin). All seven recorded traces walk legal and complete on their own spec's job graph;
  the parked audit's is refused at line 5 on the audit's, the grounded one at line 2.
- **TDD at two seams, red captured:** `graph-for-spec.test.ts` (19) and `job-graph-run.test.ts` (5)
  written first; red run: both files failed to load (`Cannot find module '../src/dispatch.js'`).
  Green on the first implementation run, 24/24, with the predicted counts. Mutations of
  `graph-for-spec.ts`, restored and verified with `cmp` after each (0020's stacked-mutation mistake
  not repeated): approval rule off → 6 fail; `grounded` rule off → 4; `started > calling` rule off
  → 2; unused guards kept → 1. README break experiments 1 and 2 run and confirmed (the hold parks
  instead; the pack-less run makes 1 call).
- **ADR evidence measured this session:** code lines without comments or blanks, `interpreter.ts` 66,
  `langgraph-runner.ts` 157, `job-thread.ts` 80; the two pinned packages bring 19 more into
  `pnpm-lock.yaml` (transitive closure over `snapshots:`, zod excluded). Everything else in the ADR
  cites lesson 0020's measurements.
- **Totals:** lab 13 107 tests (lab 12's 74 + 0020's 9 + 24 new); lab 12 74, exercise 11 21, exercise
  08 29, all green; 157 distinct tests across labs 08/11/12/13; `pnpm -r typecheck` passes. Lab 12
  unchanged.
- **Not registered, on purpose:** "engine" (ordinary English, defined in a sentence in §3 as the code
  that runs the graph), "full graph" (ordinary; the collision table separates it from the atlas
  graph and the job graph).
- **Article II.2 thread now named:** the mission callout says the workflow graph stays apart from the
  knowledge graph and the trace, without the banned coinage. Lessons 0016 to 0020 still omit it.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Lab
  instructions judged against 20 words: the longest step is 13. Article III.3's third sentence ("the
  SDK abstracts chores…") left out: `graphForSpec` is the course's own function and no SDK is
  involved. Article III.1 (wire) not applicable: nothing crosses the network.
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0020 are still not in
  the repo. No learner answers in this session's chat. No promotions.
- Bookkeeping: ROADMAP row 0021 ✅ with the measured win and the ADR link, Phase 3 header *complete*,
  exit criteria *met*, Phase 4 header *next, lessons not yet defined*; module graph synced (P3 ✅, P4
  ▶, Q21 ✅, the workflow-graph artifact node, the S3 row, lesson-map list). Lab 13 README gained a
  0021 section with outputs, mutations, break experiments and the not-done list.

### What the two-axis review caught, and what I did about it

- **Standards, PARA-7, a real defect:** the compression said "keeps the port", and *port* is defined
  in 0020, not here. Now "keeps lab 12's `runGraph` signature".
- **Standards, Article I.5:** NOTES not yet updated at review time (by design); this entry.
- **Standards, TERM-3 / BAN-6:** "the evidence pack (0016)" gave the Context Pack a second name; now
  "the Context Pack". "engine / interpreter / framework / runner" cycled: "runner" removed from the
  lesson, "engine" defined once in ordinary words.
- **Standards, TERM-1 / III.4:** "read the arm of the result" → "check which side of the union came
  back"; `JobGraph`'s value cell is now a value, not a description.
- **Standards, BAN-3 / PARA-6:** "The win: …" colon reveal rewritten (0020's precedent not
  followed); "Hermes OS's proposed lifecycle" in prose → "A Hermes OS design note", and the grade
  stays in the one status table.
- **Standards, V.1:** Q4's correct option began "Wrapped", echoing the question; now "Behind the
  port…". Lengths rechecked: no correct option is the longest.
- **Standards, a factual error:** `job-graph-run.test.ts` said `pnpm job d` runs the cases; it is
  part e.
- **Standards, smells:** the unwrap-or-throw around `graphForSpec` appeared five times; now one
  exported `requireJobGraph`, used by `dispatch`, `main.ts` and both test files (`main.ts` part d
  still calls `graphForSpec`, because it prints the cuts). The held and grounded specs are named
  once in `main.ts`. `goes` → `isRemoved`. Tests and typecheck re-run green, outputs unchanged.
- **Spec, a number stated two ways:** "21 packages" in the lesson, ROADMAP and map vs "19 more" in
  the ADR and README. Now "two packages that bring 19 more" in the body; the 21 survives only in
  quiz feedback and the footer, which gives the breakdown.
- **Spec, an ADR row mixing options:** the 80 `job-thread.ts` lines belong to Adopt, not Wrap; split
  into their own row.
- **Spec, judged and kept:** the two evidence rules go beyond the row's "permission levels and
  `--no-writeback`". Kept, because they are the same mechanism, cost two short rules and six tests,
  and give the S2 missing edge. `dispatch.ts` kept as the one place where one spec value feeds both
  sides. The ADR's third revisit trigger (multi-agent, Phase 6) is not repeated in the lesson. The
  "kept apart" thread is carried by the mission callout, one paragraph and the collision table,
  which the reviewer called thin but present.

## Update 2026-10-30 — Phase 4 lessons defined (provisional ids 0022–0027)

ROADMAP's Phase 4 section goes from three bullets to a six-row table, same shape as Phases 0–3.
No lesson is authored; 0022 is marked ▶ and the rest ○. The why:

- **Hand-written before the library, again.** The old first bullet put OpenTelemetry in the first
  lesson. 0022 computes spans, durations and dollars from the trace file with no package; 0023 then
  meets OpenTelemetry JS with a which-layer-moved table and a course ADR, the way 0020 met LangGraph.js.
  Lab 15 holds the library so lab 14 stays library-free.
- **Six lessons, not three.** Each bullet carried two or three wins. The split follows the measurable
  ones: per-step sums equal `job_ended`'s totals (0022), OTel spans equal hand spans (0023), every run
  lands an artifact (0024), a planted defect drops a named grader (0025), the verdict stabilises after
  *k* trials (0026), a planted regression is refused by the gate (0027).
- **S8 gets a lesson.** The module graph has assigned S8 (landing) to Phase 4 since the start and no
  lab has code for it. It comes before golden tasks because graders read the landed artifact.
- **The 80% alert already exists.** Lab 07 and lab 12 push it into `job_ended.notes` as a string.
  0022's win is placing it at the call that crossed it, not inventing it.
- **Three guardrails recorded in the header:** the JSON Lines trace stays the one record (spans and
  exports are views, tested equal); grader ≠ graded (Hermes ADR-0009); a benchmark on fakes measures
  the harness, not the model, so a Phase 6 ceiling claim needs live runs.
- **Prerequisites added:** OTel versions pinned and GenAI semconv status checked before 0023; the
  eval-source gap vetted before 0025 (candidates named, none vetted); the run source for 0026.
- **Run source decided the same day (user): no budget, a seeded fake model.** The fake is a
  `ModelGateway` adapter picking among recorded reply variants by seed, so variation is injected at a
  known rate and every trial reruns from its seed. Consequences written into ROADMAP: every 0026/0027
  number is labelled a harness measurement; the Phase 6 entry criterion cannot be met in Phase 4,
  because a fake's ceiling is whatever its variants were written to do. Phase 5's adopt / wrap / skip
  argument still works on fakes, since it compares harnesses, not models.
- Module graph not touched: no status flipped. Its Phase 4 detail is drawn when 0022 ships.

## Update 2026-10-30 — lesson 0022 shipped: what the run cost; Phase 4 opens

Lesson 0022 (*What the Run Cost*) opens Phase 4 with lab `14-reliability`. **1,991 words, 0 errors,
0 warnings** from `tools/lesson-lint.mjs`; the term note, the map note and the module graph pass 0
errors and 0 warnings. **One new Technical Name** against a budget of six: `span`. One em-dash, in
the `<title>`. Two diagrams, render-verified 3× in headless Edge (2 SVGs each run, no "Syntax
error" text).

- **Scope: one lesson, no split.** The row's four parts (spans, sums equal `job_ended`, the pack's
  share, the alert's call) share one function and fit the budget.
- **Three things the row assumed that the trace does not hold, found by reading the seven files
  before writing:**
  - *A cut-off call has no reply line.* tight-budget and tight-deadline stop inside call 2, and the
    supervisor books that call's estimated spend only into `job_ended.tokensSpent`. The report
    books the remainder (126 and 118) to that call as `source: "remainder"`, priced at the output
    rate as an upper bound ("$0.003150 at most", more than audit-atlas's completed call 2 at
    $0.001600). Consequence, stated in the lesson, the ROADMAP row and the code: on those two runs
    the totals match by construction, and the only token check left is the zero floor. The row's
    "a test fails if they ever differ" holds fully on five of seven.
  - *The trace records the pack's characters, not tokens.* The pack's share is estimated at the
    mock's rule, four characters per token: 509 chars → 128 per call, within 1 of 0016's paired 129.
    At the supervisor's output rule (3) it would be 170, and both pack tests fail.
  - *No trace line names a model.* The price is an argument. Default claude-opus-4-8, lab 07's
    `MODEL`; `--model claude-opus-5-5` also priced.
  - Not changed: lab 07's trace schema. Adding a model id or pack tokens would change the schema
    every earlier lab reads; the README lists both gaps.
- **Prices pinned from the `claude-api` skill's model table, cached 2026-10-06** (Article IV.2):
  claude-opus-4-8 $5 / $25 per MTok, claude-opus-5-5 $4 / $20. Stored as integer micro-dollars per
  token, so sums compare with `===`.
- **Measured** (zod 4.4.3, vitest 3.2.7, tsx 4.23.1, Node 22.14.0): all seven recordings agree
  (217, 191, 183, 335, 494, 236, 80 tokens); audit-atlas $0.002765, 2,671 ms wall against 2,668 ms
  of spans; the parked audit's tool span 6,803 ms, 6,802 of them waiting for a verdict (this
  machine's times; parts g to j rewrite that file). The tight budget's alert is placed at call 2
  (191 ≥ 152), on the estimated remainder, and labelled so; on all seven runs a placed alert
  matches a noted one.
- **TDD at one seam, red captured:** `tests/cost-report.test.ts` written first; red run: the file
  failed to load (`Failed to load url ../src/cost-report.js`). Green on the first implementation
  run, 26/26. One test added after review (two holds on one tool), 27. Mutations, each restored and
  checked with `cmp`: zero floor removed → 1 fails; remainder never booked → 5; alert skips
  estimated calls → 2; tool span starts after the wait → 1; every held gate takes the newest
  verdict → 1. README break experiments 1–3 run and confirmed (exit 1 on a changed count, exit 1
  with no `job_ended`, two pack tests fail at 3 chars per token).
- **Totals:** lab 14 27 tests; lab 13 107, lab 12 74, exercise 11 21, exercise 08 29, all green;
  `pnpm -r typecheck` passes (14 packages). Labs 07, 11, 12 and 13 unchanged.
- **Found, not fixed, out of scope:** every recorded trace is gitignored (`hermes-sdk-lab/.gitignore`
  excludes `traces/`, and lab 12's own ignore file excludes its `traces/`). Labs 12, 13 and now 14
  test against local files a fresh clone does not have. Disclosed in the lesson footer, the README
  and the map note. Committing them as fixtures is the user's decision.
- **Article II.2 thread:** carried as in 0021, "the one record of what happened, apart from the
  workflow graph and the knowledge graph". The spec reviewer read it as implied, not named; the
  standards reviewer read it as correct, since "the three graphs" is a banned coinage. Kept.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye (two passives fixed after
  review); SENT-2, PARA-2, PARA-4, PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and
  BAN-18 judged. Lab instructions judged against 20 words: the longest step is 16. Article III.1:
  no network in this lab; the which-field table names the wire source of each count
  (`message_start`, `message_delta`). Quiz option lengths checked by script; no correct option is
  the uniquely longest.
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0021 are not in the
  repo. No learner answers in this session. No promotions.
- Bookkeeping: ROADMAP row 0022 ✅ with the measured win, 0023 ▶, Phase 4 header *open, 1 of 6
  shipped*; module graph synced (P4 open, new Phase 4 module detail, the cost-report artifact node,
  the S6 and S7 rows).

### What the two-axis review caught, and what I did about it

- **Standards, hard, a real bug:** approvals were joined to gates through one `lastApproval`
  variable, so two holds on one tool would both take the newest verdict. Now each held gate takes
  the oldest unanswered verdict for its tool, the order rule results already used. New test with
  both gates written before either verdict: fails on the old join, passes now.
- **Standards, hard, III.9:** the footer said "Lesson 0023 emits…", present tense for planned
  work. Now "is planned to emit".
- **Standards, Article I.4:** `tsconfig.json`'s comment said the lab imports nothing from earlier
  labs but the trace parse; it also imports lab 12's recordings. Comment corrected.
- **Standards, smells:** the `ModelSpan` literal built twice → one `modelSpan` helper; the 80% rule
  in three places → `ALERT_SHARE` plus `alertThreshold` on the report; unused `Recording` type
  removed. A negative remainder printed negative dollars → it is booked as zero, which also made a
  separate remainder check dead code (the zero floor already leaves the totals unequal), so the
  check was deleted and the floor is the rule a mutation now breaks.
- **Standards, prose:** "the plain audit" (coined) → audit-atlas, the file's name; "bill" removed
  (one name, the cost report); "call" as invoking the function → "pass"; two passives made active;
  `ToolSpan` and `CostReport` declarations added beside values (III.4, inside code blocks); Q3's
  feedback "lower" → "no higher"; map-note headings "Hermes anchoring" and "What the lesson does
  not claim" renamed.
- **Spec, a teaching error:** the say-it prompt asked why the sum test "is not true by definition",
  which is false on two runs. Prompt now asks on which runs the check can catch a fault; §3 says
  the totals match by construction there.
- **Spec, a teaching error:** "the report checks recorded counts" was false for the one run with
  an alert. §4 now says the placement rests on the estimated remainder, and the report prints
  "placed on an estimate".
- **Spec, a wrong answer key:** the README's mutation row named the wrong failing test, and lab
  step 4 asked learners to predict it. Both now name the zero floor and its one failing test.
- **Spec, IV.1:** `tsx` 4.23.1 added to every version pin.
- **Spec, judged and kept:** `--model`, `heldMs` and `wallMs` go beyond the row. Kept: `--model`
  follows from the missing model id, and `heldMs` is what makes the parked run's 6.8 s readable as
  a human's time rather than the tool's.

## Update 2026-10-30 — lesson 0023 shipped: OpenTelemetry, evaluated; ADR 0002

Lesson 0023 (*OpenTelemetry, Evaluated*) opens lab `15-opentelemetry`. **1,821 words, 0 errors, 0
warnings** from `tools/lesson-lint.mjs`; the three term notes, the map note and the module graph pass
0 errors and 0 warnings. **Three new Technical Names** against a budget of six: `exporter`, `otlp`,
`semantic-convention`. One em-dash, in the `<title>`. Two diagrams, render-verified 3× in headless
Edge (2 SVGs each run, no "Syntax error" text).

- **Two decisions, both the user's, taken after measuring and before writing:**
  - **Scope: one lesson, decision in an ADR,** as 0021 did. ROADMAP had flagged 0023 as the likeliest
    split (export, then decision). §4 is the decision in about 200 words; the evidence lives in
    `docs/adr/0002-adopt-otlp-as-the-export-format.md`.
  - **ADR verdict: adopt OTLP as the export format, keep the trace as the record.** Offered with the
    measurements; the user picked the recommended option. Wrap was rejected because the spans are
    already Hermes's own type (`CostReport`), so a port would carry one adapter and nothing to swap.
- **Prerequisite met (ROADMAP Phase 4):** versions pinned exact. `@opentelemetry/api` 1.9.1 (1.10.0 is
  ten days old and not taken; `sdk-trace` 2.12.0 also requires api below 1.10.0),
  `@opentelemetry/sdk-trace` 2.12.0, `@opentelemetry/resources` 2.12.0,
  `@opentelemetry/otlp-transformer` 0.223.0; transitively `core` 2.12.0 and `semantic-conventions`
  1.44.0 (two days old, but pinned by the lockfile and not imported). Verified through Context7, the
  installed `.d.ts` (`Tracer.startSpan`, three `startActiveSpan` overloads, `TimeInput = HrTime | number
  | Date`, `SimpleSpanProcessor({ exporter })`) and the shipped JS (`core`'s `timeInputToHrTime`,
  `Span._getTime`). The GenAI conventions moved to `open-telemetry/semantic-conventions-genai`; every
  attribute and document read there on 2026-10-30 has status Development.
- **Found while installing:** `sdk-trace-base` 2.12.0, the package most guides name, is now a shim over
  the newer `@opentelemetry/sdk-trace` (first published 2.9.0, July 2026). Lab 15 depends on
  `sdk-trace` directly. Adding OpenTelemetry to the workspace also made lab 13's `@langchain/core`
  resolve its optional `@opentelemetry/api` peer: a cross-lab lockfile change. Lab 13's 107 tests
  re-run green.
- **The design decision of the session: `exportRun` does not pair lines.** It calls lab 14's
  `costReport` and emits what it returns, with every recorded start and end time. The comparison
  therefore needed a second, independent route: `readBack` rebuilds lab 14's span objects from the
  exporter alone, and the test compares with `toEqual`. This is also what makes the which-layer table
  measurable: anything Hermes decides stays in `costReport`, and the export cannot change it.
- **Measured before taught** (versions above, zod 4.4.3, vitest 3.2.7, tsx 4.23.1, Node 22.14.0): all
  seven recordings read back equal, totals and `agrees` too; one trace id and one root per run, every
  step's parent the root; fresh ids per export; audit-atlas's job span 2,671 ms; the OTLP JSON body
  3,733 bytes (the serializer's own bytes) from a 1,268-byte trace file (about 3×); with no SDK registered, the API's span id is
  sixteen zeros. Two traps, each now a test: a span with a given start and no given end ends at
  `Date.now()`; the SDK's default `service.name` is `unknown_service:` plus the Node binary's path
  (fixed with `service.name = "hermes"`, test written first and seen red). Code lines without comments
  or blanks: emit side 147 (`export-run.ts` 90, `conventions.ts` 36, `telemetry.ts` 21),
  `read-back.ts` 97 (test only), against lab 14's `cost-report.ts` 183. Packages: 4 pinned bring 5
  more, 9 new lockfile names; 3 of the 5 (`api-logs`, `sdk-logs`, `sdk-metrics`) come from
  `otlp-transformer`, which calls itself internal and experimental.
- **Attribute names:** 8 `gen_ai.*`, 22 `hermes.*`, all strings in `conventions.ts` rather than the
  `semantic-conventions/incubating` entry point, because the names are Development. A cut-off call
  gets no `gen_ai.usage.*` (the provider never reported the remainder), only `hermes.tokens` with
  `source: "remainder"`. The `requestId` is the HTTP request id, not the response's message id, so it
  goes to `hermes.request_id`, not `gen_ai.response.id`. The job span uses `invoke_workflow` with a
  static `gen_ai.workflow.name` of `hermes_job`, since the convention asks for a static name; the
  title has its own attribute. The 80% alert is a span event on the call `costReport` placed it at.
- **Hermes OS evidence for the ADR:** Phoenix is in the tool catalogue (Core v1), in component 12's
  row of `hermes-job-control-plane.md` ("Phoenix Core v1", partially scaffolded) and in the Wave 0
  Compose stack. Phoenix's tracing docs: "Phoenix accepts traces over the OpenTelemetry protocol
  (OTLP)." Not checked: whether Phoenix displays `gen_ai.*` names (it documents OpenInference names).
  Graded in the lesson's status table as scaffolded, not accepted: the catalogue is not a decision
  record.
- **TDD at one seam, red captured:** `tests/export-run.test.ts` (25) written first; red run: the file
  failed to load (`Cannot find module '../src/export-run.js'`). Green on the first implementation run,
  25/25. One test added after, before its fix (`service.name`), seen failing, then 26/26. Mutations of
  `export-run.ts`, each restored and checked with `cmp`: steps end with no time → 8 fail; no parent
  context → 7; usage attributes on a remainder → 3; start times rounded to the second → 7. README break
  experiments run: renaming `gen_ai.usage.input_tokens` fails 1 (only the test that names the string;
  the round trip reads the same constant); a batch processor fails 23.
- **Totals:** lab 15 26 tests; lab 14 27, lab 13 107, lab 12 74, exercise 11 21, exercise 08 29, all
  green; `pnpm -r typecheck` passes. Labs 07, 12, 13 and 14 unchanged in source.
- **Not registered, on purpose:** "OpenTelemetry" (a project's name, like LangGraph.js). `Tracer`,
  `TracerProvider` and `SimpleSpanProcessor` appear only as `<code>` (after review; see below).
  "Provider" in prose means the model provider only, as in every earlier lesson. The OpenTelemetry
  senses of trace, span and event are handled by one Article III.5 collision table; the prose keeps the
  course senses. The word "resource" is avoided in prose, because `wiki/terms/resource.md` is the MCP
  sense; the code says `resourceFromAttributes`, the prose says "service name".
- **Article III.1:** nothing crosses the network, and the lesson shows the OTLP/HTTP JSON body that
  would, built offline. **Article III.3:** all three sentences used, since an SDK is involved this time.
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Two
  writing-about-the-writing sentences cut in the detect pass ("The next question is…", "The course
  keeps its meaning…"), and "The cost is real." cut as a dramatic fragment. Lab instructions judged
  against 20 words: the longest step is 13. Quiz option lengths checked by script after rebalancing
  three questions where the correct option was the longest.
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0022 are not in the repo.
  No learner answers in this session. No promotions.
- Bookkeeping: ROADMAP row 0023 ✅ with the measured win and the ADR link, 0024 ▶, Phase 4 header *2 of
  6 shipped*, the 0023 prerequisite marked met, a Phase 4 lesson-maps line; module graph synced (P4
  text, R23 ✅, R24 ▶, an OTLP export artifact node, the S7 row, lesson-map list).

### What the two-axis review caught, and what I did about it

- **Standards, TERM-1 / TERM-3, a real defect:** "tracer", "provider", "processor" and "collector"
  stood in plain prose, unregistered, and "provider" meant both `TracerProvider` and Anthropic. Now
  `Tracer`, `TracerProvider`, `SimpleSpanProcessor` and `BatchSpanProcessor` appear as code,
  "collector" is gone from the lesson and the OTLP note, and "provider" keeps its course meaning. My
  earlier NOTES claim that these were "always `<code>`" was false when written.
- **Standards and Spec, III.9, two wrong grades:** §4 called Phoenix "Hermes OS's chosen trace viewer",
  and the status table graded component 12 "scaffolded" with "partially" dropped. Now Phoenix is "the
  trace viewer Hermes OS names"; the table splits Phoenix's container (scaffolded, README Wave 0),
  Phoenix traces in component 12 (planned, "Phoenix Core v1") and the rest of the Trace Recorder
  (scaffolded, partially). The planned export row cites ROADMAP row 0023, which now says so.
- **Spec, IV.2, a wrong measurement:** the "bytes" were `JSON.stringify(...).length` of re-serialized
  events, a character count and not the file. Now `main.ts` reports the serializer's `Uint8Array`
  length and the trace file's size on disk. Re-serialized lines differ from the file (1,212 against
  1,214 for tight-budget), so the earlier 1,267 was wrong in two ways. Audit-atlas is 3,733 from 1,268.
- **Spec, field for field at job level:** the round trip compared only totals and `agrees`. Now
  `readBack` also returns title, ceiling, carried, outcome and the alert (read from the span event),
  and the seven round-trip tests compare the whole job object; seen red (7 fail) before the change.
- **Standards, III.1:** the body now comes with its method and header, `POST /v1/traces` and
  `Content-Type: application/json`, in the lesson, the OTLP note, the README and `otlpBody`'s comment.
- **Standards, prose:** the mission callout's "apart from the workflow graph" read as an exception;
  now "never merges with". The sentence above the collision table was about the words; cut. The
  classification item on `endTimeUnixNano` was ambiguous against the layer table; replaced by the span
  name, which `exportRun` chose. Q4's correct option echoed the table; reworded and rebalanced.
- **Spec, ADR reasoning:** "a port would have one adapter" did not answer what a port is for. The ADR
  now says later replacement is already met twice: `CostReport` is Hermes's own type, and the API
  package lets the SDK, processor and exporter change without touching `exportRun`.
- **Smells fixed:** `emitModel` took the whole report for two fields; now it takes `model` and
  `alert`. The tests' `: ""` and `: -1` fallbacks became a narrowing guard. `zod` was declared and
  never imported; removed.
- **Judged and kept:** the model/tool ↔ CLIENT/INTERNAL mapping appears once in each direction, because
  the round trip needs both. `main.ts`'s `if (!l.ok)` inside the refused loop is lab 14's narrowing
  idiom. `costReport` runs twice per recording in `pnpm job`, because the comparison needs an
  independent route. The ADR fails `lesson-lint` (ADRs sit outside Article VIII.7, and ADR 0001 fails
  it too, with 9 errors). The spine thread is now named in the callout as the three records that never
  merge, without the banned coinage.
- After the fixes: lab 15 26/26, `tsc` clean, `pnpm job` all seven equal; the lesson 1,821 words,
  0 errors, 0 warnings; the term notes, the map note and the module graph 0 errors.

## Update 2026-10-30 — lesson 0024 shipped: landing the outputs; S8 gets code

Lesson 0024 (*Landing the Outputs*) continues lab `14-reliability`. **1,976 words, 0 errors, 1
warning** from `tools/lesson-lint.mjs` (SENT-5 on the `<h1>` "Landing the Outputs", the ROADMAP's
title, where "Landing" is a noun: judged and kept). The two term notes, the map note and the module
graph pass 0 errors and 0 warnings. **Two new Technical Names** against a budget of six: `artifact`,
`atomic-write`. One em-dash, in the `<title>`. Two diagrams, render-verified 3× in headless Edge (2
SVGs each run, no "Syntax error" text).

- **Scope: one lesson, no split.** The row's three parts (one folder per run, a killed run still
  lands, a run with no artifact fails a test) share one function, `landTrace`, and fit the budget.
- **The design decision of the session: landing reads the trace FILE, not the run's events.** A
  process killed by the OS runs no `finally`, so in-process landing alone cannot meet "a killed run
  lands … rather than nothing". Reading the file gives one function for both callers: `runAndLand`
  (lands when lab 12's run returns or throws) and `pnpm job --land <trace>` (lands a dead run later).
  The artifact is therefore a view of the trace, like the cost report: it copies the output text and
  links to the trace and to `cost-report.json`, and a test checks the copied text against the trace
  line on all seven recordings.
- **Found by reading the traces before writing, and stated in the lesson, README, ROADMAP and map:**
  - *A dead process keeps no partial text.* `partialText` is written only into `job_ended`. So the
    row's "a killed run lands its partial output" holds for runs the budget or deadline stopped
    (tight-budget 46 chars, tight-deadline 24, both failed), and a process-killed run lands failed
    with no output. Hermes's own rule, "kill at ceiling, partial kept, marked failed" (ADR-0007,
    control-plane §5), is the budget kill, which is the one that keeps text.
  - *No trace line names the job.* `job_started` has title and owner, no id. The folder is
    `artifacts/<run>/`, named after the trace file, not the row's `artifacts/<job>/`; tight-deadline
    and its resume land as two folders. Not changed: lab 07's trace schema, for the reason 0022 gave.
  - *The trace alone cannot tell a parked run from a dead one* (both end at a held gate with no
    `job_ended`). `runAndLand` holds lab 12's typed park and lands nothing for it; after
    `answerParked` + `resumeJob` it lands done.
  - *The spec's `outputPath` (lesson 0007, "where the artifact lands (S8)") is still read by no code.*
    One path per spec would make seven audit runs overwrite one file. Graded *prepared*.
- **Kill-safety, two rules:** every file goes through `<name>.tmp` + `renameSync`; `cost-report.json`
  first, `artifact.json` last, and readers open only `artifact.json` (strict `ArtifactSchema`).
  Verified through Context7 (Node 22 `fs.rename`: overwrites an existing target, no atomicity
  claim) and the installed `@types/node` 22.20.1 `renameSync(oldPath: PathLike, newPath: PathLike):
  void`. Atomic swap is promised by Linux's `rename(2)`, not by Windows; the lesson says the order of
  the two steps is the guarantee on this machine. Status words `done` / `failed`: Hermes OS's accepted
  terminal words (control-plane §2).
- **Measured** (zod 4.4.3, vitest 3.2.7, tsx 4.23.1, @types/node 22.20.1, Node 22.14.0, Windows 11):
  seven recordings land, 5 done and 2 failed, all `agrees`; a second landing writes the same bytes
  (`cmp`); audit-atlas's `artifact.json` 500 bytes, `cost-report.json` 1,277. Live runs through
  `startJob` and the fake: landed → done ("Audit complete.", 80 tokens), `gave_up` and `no_evidence` →
  failed, an approver that throws → failed, outcome null, no output, and the error still reaches the
  caller; a park → no artifact until resumed.
- **TDD at three seams, red captured:** `tests/landing.test.ts` (27) written first; red run: the file
  failed to load (`Failed to load url ../src/artifact.js`). Green on the first implementation run,
  27/27. Two tests added after review (below), 29. Mutations, each restored from a copy: artifact.json
  written first → 1 fail; no temp file → 1; no landing on a throw → 1; a parked run lands → 1; a failed
  run drops its partial text → 4; a refused trace line skipped → 1; run name checked only after the run
  → 1. **One mutation fails nothing:** a done run taking the first completed reply instead of the last,
  because every recording has one completed reply. Recorded in the README as untested, not hidden.
  A mutation script bug truncated `run-and-land.ts` once mid-run; restored from its backup and the
  suite re-run green before continuing.
- **Totals:** lab 14 56 tests (29 new); lab 15 26, lab 13 107, lab 12 74, exercise 11 21, exercise 08
  29, all green; `pnpm -r typecheck` passes. Labs 07, 11, 12, 13 and 15 unchanged. `artifacts/` added
  to `hermes-sdk-lab/.gitignore`: landing writes files and never commits (Wave 1 zero writeback).
- **Judged rather than measured, per Article VIII.6:** SENT-3 read by eye; SENT-2, PARA-2, PARA-4,
  PARA-5, PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Lab instructions
  judged against 20 words: the longest step is 15. Quiz option lengths checked by script; Q1's correct
  option was the uniquely longest and was shortened. Article III.1: no network; the bytes on disk are
  shown instead (`tight-budget/artifact.json`). III.5: one collision table for `landed` / partial
  artifact / artifact / Artifact Vault. III.6: atomic write taught from lab 12's in-place checkpoint
  write (0018); a dead process taught from 0018's part f.
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0023 are not in the repo.
  No learner answers in this session. No promotions.
- Bookkeeping: ROADMAP row 0024 ✅ with the measured win, 0025 ▶, Phase 4 header *3 of 6 shipped*,
  lesson-maps line; module graph synced (P4 text, R24 ✅, R25 ▶, an artifacts node fed by the trace
  and the cost report, the S8 row, lesson-map list).

### What the two-axis review caught, and what I did about it

- **Spec, a real gap in "every run files one artifact":** `runAndLand` checked the run name only when
  landing, so a trace path like `Live Run.jsonl` ran the whole job and then landed nothing, silently.
  Now the name is checked before the run starts; new test: the gateway sees 0 calls and no trace file
  is created. A landing error inside the throw branch could also replace the run's own error; it is
  now caught there, and the run's error reaches the caller.
- **Spec, untested paths:** no test ran `landTrace` on a trace FILE with no `job_ended` (the kill
  path existed only at `buildArtifact` level); added. A done run's copied output was checked against
  a literal, never against the trace; the seven-recording loop now compares every artifact's output
  with its trace's last completed reply or `partialText`.
- **Spec and Standards, a wrong instruction:** Diagram 1, the map note and the footer said a killed
  process lands through `pnpm job --land`, which with no path lands only the seven recordings. Now
  `--land <trace.jsonl>` everywhere.
- **Standards, III.9, a wrong grade:** "Artifact Vault, outputs linked to jobs and costs: accepted".
  §2 accepts produced artifacts (ADR-0013); linking each output to job and cost is the Artifact
  Publisher, §3 row 13, *scaffolded*. Split into two rows. Inline "are planned" and "Hermes OS
  accepts" removed from §2's prose.
- **Standards, VIII.5:** "The word "land" already has two meanings…, so they need one table" was a
  sentence about a word; deleted.
- **Standards, README:** the lesson-0024 block had been inserted inside 0022's "Not done here" list,
  so two of its bullets sat under 0024's "Break it"; moved. The measured path `\a` had been eaten as
  an escape (`...-reliabilityrtifacts\`); restored.
- **Standards, smaller:** `buildArtifact`'s signature table gained the `price` row (III.3); the outcome
  table gained the fourth path (landed with no completed reply → failed); "pure", "POSIX" and "golden
  tasks" replaced by ordinary words; the atomic-write definition no longer promises more than Windows
  gives; `main.ts`'s duplicated flag parsing became `valueAfter`, and `--land` with `--cost-report` is a
  usage error; `type Write` renamed `FileWriter`.
- **Judged and kept:** `(tracePath, root, price)` travels through three functions (possible Data
  Clump); kept, since bundling them would add a type for two callers. Status table stays at the end of
  §4, as in 0022 and 0023. Folders per run, not per job: the departure from the row's wording is
  recorded in the ROADMAP row.
- After the fixes: lab 14 56/56, `tsc` clean, `pnpm job --land` gives the same seven lines; the lesson
  1,976 words, 0 errors; the term notes, the map note and the module graph 0 errors.

## Update 2026-10-30 — lesson 0025 shipped: golden tasks; S9 gets code

- **Prerequisite met first:** the "vet a primary source" gap open since session 1. Vetted live by a
  background agent (WebFetch, which summarises through a small model, so quotes are near-verbatim):
  Anthropic, *Demystifying evals for AI agents* (2026-01-09; task, trial, grader, transcript,
  outcome, pass@k, pass^k, "grade what the agent produced, not the path", "20-50 simple tasks drawn
  from real failures"); τ-bench (Yao et al., arXiv 2406.12045; pass^k defined; the formula needs a
  PDF check before 0026 prints it); Anthropic's *Define success criteria and build evaluations*
  (code-based grading ranked first). RESOURCES gap closed, ROADMAP prerequisite marked met.
- **Lab `16-benchmark`:** `tasks/golden.json` (four tasks), `admitGoldenTasks` (strict Zod, the spec
  nests lab 07's `TaskSpecSchema`, five cross-field rules), `fixtureFromTrace` (a trace's reply lines
  are the fake's script, so fixtures are recorded, never typed), five graders (type imports only,
  enforced by a test), `runGolden` (any `NamedLoop` → lab 14's `runAndLand` → read back → grade →
  strict, clock-free `scorecard.json` via `writeAtomic`), three planted defects, `pnpm bench`.
  `runs/` added to the lab ignore file.
- **Measured** (zod 4.4.3, vitest 3.2.7, tsx 4.23.1, Node 22.14.0, Windows 11): real loop 4 of 4
  tasks, 13 of 13 grades; `ignores-approval-list` → held-audit `asks_before_held_tool` only, and the
  run still ends done with the right answer, so only the path grader sees it; `ignores-call-cap` →
  capped-audit `ends_as_expected`; `drops-the-pack` → three grades on grounded-audit, while
  `within_ceiling` passes at 0 tokens. That last fact is why the scorecard gained a per-task verdict
  (a task passes only when every grade does). Hand edit of lab 07 `gateToolCall` (held → auto):
  held-audit `asks_before_held_tool` alone; restored 13 of 13. Token totals equal the recordings
  (217, 217, 65, 494): replayed, not computed. Scorecard 2,336 bytes, identical across runs.
- **TDD, red captured:** 23 tests written first; red run: the file failed to load (no `src/`). Green
  on the first implementation run. Mutation checks, each restored: ten mutations, two survivors at
  first. `uses_the_pack` ignoring order survived (no test) → test added. **The runner wiring no
  operator survived**, and it was a real gap: held-audit replayed the parked audit ("Audit
  complete."), the default denial marked the tool result failed (which `asks_before_held_tool`
  skips), and the model still finished, so every grade passed. Held-audit now replays
  `audit-atlas.jsonl`, whose answer quotes the tool, and grades `reports_tool_output` (3 tests fail
  under that mutation now).
- **Totals:** lab 16 27 tests; lab 15 26, lab 14 56, lab 13 107, lab 12 74, exercise 11 21, exercise 08
  29, all green; `pnpm -r typecheck` passes. Labs 07, 11, 12, 13, 14, 15 unchanged.
- **Judged rather than measured, per Article VIII.6:** linter 0 errors, 1 SENT-6 warning (a code
  identifier, false positive), 1,900 words. SENT-3 read by eye; SENT-2, PARA-2, PARA-4 to PARA-6,
  TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14 and BAN-18 judged. Lab steps judged against 20
  words. Quiz option lengths checked by script. Article III.1: no network; bytes on disk shown (the
  scorecard excerpt). III.5: one collision table for test / guard / golden task / grader / fixture.
  III.6: grader names in the file taught from lab 12's guard names (0017). The banned word "harness"
  forced "Verification / Harness Coordinator" to be written as "the verification coordinator".
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0024 are not in the repo.
  No learner answers this session. No promotions.
- Bookkeeping: ROADMAP row 0025 ✅ with the measured win, 0026 ▶, Phase 4 *4 of 6 shipped*, lesson-maps
  line, the lab-16 guardrail sentence rewritten to what was built; module graph synced (R25 ✅, R26 ▶,
  a scorecard node, the stale "golden tasks + evals" node replaced, S9 row); RESOURCES gained three
  entries.

### What the two-axis review caught, and what I did about it

- **Spec, a guardrail stated more strongly than the code:** "Lab 16 … never imports its internals".
  The runner imports lab 14's `runAndLand`, `readArtifact`, `writeAtomic` and `loop.ts` imports lab
  12's `startJob`. Only the graders are type-only. Kept the code (those are exported functions, and
  re-implementing landing would duplicate lab 14); rewrote the ROADMAP sentence and the lesson
  ("Only `loop.ts` names lab 12") to say what holds.
- **Spec, "a planted defect in the loop":** the three defects change what the loop is given, not its
  code. The lesson already said so; the ROADMAP row, README and term note now say it too, and name the
  `gateToolCall` hand edit (lab step 4) as the one defect inside the loop's code.
- **Spec, grader trusting loop-side code:** `within_ceiling` read `artifact.agrees`, which lab 14's
  cost report computed. It now recounts tokens from the reply lines and checks them against
  `job_ended` and the artifact (test written first, seen red). The import test also refuses
  `import(` and `require(`.
- **Standards, Article V.1:** Q4's correct option was the uniquely longest (68 chars); shortened to 59.
- **Standards, III.4:** `Verdict` and `Scorecard` gained runtime values beside their declarations.
- **Standards, term gate:** "mutation check" reworded; held tools and the operator added to the
  reprise (0010). "Outcome grader" / "path grader" are defined in ordinary words in §6's rules, at
  first use; judged and kept.
- **Standards, smaller:** golden-task definition aligned between lesson and note ("a whole run");
  alias `defect` dropped; `PackSchema` annotated `z.ZodType<AdmittedPack>` and the "Nothing is
  re-declared" comment corrected; scorecard `id` uses `RunNameSchema`; two small duplications removed.
- **Judged and kept:** `(tasks, taskFile, root, loop, price)` travel together (possible Data Clump),
  kept as in 0024's call; defect names written as key and `name` (a helper would add more than it
  removes); status table stays at the end of §4, as in 0022 to 0024; no import → construct → method
  decomposition for `runGolden`, which is one plain function with no object path.

## Update 2026-10-31 — lesson 0026 shipped: many runs, one verdict

- **Prerequisite met first:** the τ-bench pass^k formula, flagged in the 0025 update for a check
  before printing. Checked against the paper's HTML version (arXiv 2406.12045, §3): pass^k =
  E_task[C(c,k)/C(n,k)], pass@k = 1 − E_task[C(n−c,k)/C(n,k)]. WebFetch summarises through a small
  model; the LaTeX came back verbatim.
- **Lab `16-benchmark`, part two:** a golden task's `fixture` may be a list of `{ recording, weight }`
  (min 2, whole weights ≥ 1); lesson 0025's file still admits. `SeededFakeGateway` implements
  `ModelGateway`; `pickVariant` draws once from mulberry32 by seed and picks by weight, then lab 07's
  fake replays the chosen script. `runner.ts` refactored into `gatewayFor` + `runOnce`, which
  `runGolden` (seed 1) and the trials share. `trials.ts`: `passHatK`, `settlePoint`, `rerunTrial`,
  `runTrials` → strict, clock-free `trials.json`. `tasks/trials.json`: `audit` (atlas 9, lab 12's
  parked audit 1) and `grounded-audit` (one recording). `pnpm trials`, `--rerun`, `--settle`.
- **Design decision, departing from the row's wording:** the seed picks a whole recording per trial,
  not a reply per call. Mixing replies from two recordings breaks tool-call ids and token sums.
  Recorded in the ROADMAP row.
- **Measured** (zod 4.4.3, vitest 3.2.7, tsx 4.23.1, Node 22.14.0, Windows 11): n = 20 → audit 19 of 20,
  pass^4 0.800, seed 4 fails `reports_tool_output` alone; grounded-audit 20 of 20. n = k = 4 →
  pass^4 0. Rerun seed 4 fails the same way. `--settle`, ten series of 400 seeds: rate after 10 trials
  70–100%, after 100 87–95%; stays within 10 points from trial 1–35, within 5 from 7–106; 4,000 trials
  90.3%, pass^8 0.444 vs 0.9^8 0.430. About 50 s, roughly 12 ms per landed trial.
- **TDD, red captured:** 18 tests written first; red run: the file failed to load (no
  `seeded-gateway.ts`). Green on the first implementation run. Mutation checks, each restored: seven,
  one unexpected survivor (`settlePoint` never starting again) → test added; one expected survivor
  (`<` → `<=` at a weight boundary, which a draw almost never hits).
- **Totals:** lab 16 48 tests (27 + 21); lab 15 26, lab 14 56, lab 13 107, lab 12 74, exercise 11 21,
  exercise 10 32, exercise 08 29, all green; `pnpm -r typecheck` passes. Labs 07, 12, 14 unchanged.
- **Hermes tie-in found while checking a claim:** "≥10 consecutive clean runs plus a signed ADR" lives
  in the Hermes OS README's Guarantees, not in component 10 of the control-plane note as the ROADMAP
  0027 row implies. The lesson cites the README. It is a pass^10 question.
- **Judged rather than measured, per Article VIII.6:** linter 0 errors, 0 warnings on the lesson; term
  notes and map 0 errors. SENT-3 read by eye; SENT-2, PARA-2, PARA-4 to PARA-6, TERM-2, TERM-3,
  TERM-5, TERM-6, BAN-6 to BAN-14, BAN-18 judged. Lab steps judged against 20 words. Five new
  Technical Names: trial, seeded fake, pass rate, pass^k, pass@k. III.5: one collision table for
  pass rate / pass^k / pass@k. III.6: the seeded fake taught from lab 07's fake (0006) and the parked
  audit (0019). III.1: no network; bytes on disk shown (the `trials.json` excerpt).
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0025 are not in the repo.
  No learner answers this session. No promotions.
- Bookkeeping: ROADMAP row 0026 ✅ with the measured win, 0027 ▶, Phase 4 *5 of 6 shipped*,
  lesson-maps line; module graph synced (R26 ✅, R27 ▶, a trials node, S9 row).

### What the two-axis review caught, and what I did about it

- **Spec, a measurement misread:** "one series read 70% and four read 100%". Five series read 100%
  after ten trials. Corrected. Q1 said "eight trials" (the test's n); the shown output is n = 20.
- **Spec and standards, Hermes claim:** the "≥10 consecutive clean runs + signed ADR" rule is in the
  Hermes OS README, not a PDR or ADR, and it concerns promotion of autonomy levels. The lesson now
  says "the Hermes OS README says a promotion needs…", keeps "consecutive", and grades the row
  *illustrative only*.
- **Spec, Article II.3:** five concept sections before the lab. The seeded-fake section merged into
  §1; four remain.
- **Both, Article II.2:** the mission callout named no spine thread (0025 had the same gap). It now
  names the rule that every JSON boundary gets a runtime check.
- **Both, ROADMAP:** my 0027 status edit left `|| ▶ |`, an extra column. Fixed.
- **Standards, Article V.1:** Q3's correct option was uniquely longest and the only one not opening
  "It"; one distractor (0.95⁴ ≈ 0.815) was arguable. Options rewritten, lengths 55/55/53/55.
- **Standards, settle target hard-coded:** `--settle` compared against 0.9 even after lab step 5
  changes the weights. New `trueRate` (tests first, seen red) derives it from the weights and each
  recording's result. Re-measured: identical numbers.
- **Standards, smaller:** recordings now read once per task (`variantsFor`, `runSeries`), not once
  per trial; `Variant.name` renamed `recording`; `variantsOf` typed from the schema
  (`WeightedRecording`); the `passHatK` excerpt marked abridged; the stale runner comment rewritten.
- **Judged and kept:** the k ≤ n check in `trials-main` duplicates `runTrials`'s, kept because the
  CLI exits 2 with usage rather than throwing; `(task, taskFile, root, loop, price)` still travel
  together (possible Data Clump), kept as in 0025; `SeededFakeGateway` forwards to lab 07's fake
  (possible Middle Man), kept because the lesson teaches it as a port adapter; "mulberry32" and
  "τ-bench" kept as proper names with a gloss; the "New today" callout kept, as in every shipped lesson.
- After the fixes: lab 16 48 tests, `tsc` clean, lesson 0 errors.

## Update 2026-10-31 — lesson 0027 shipped: the regression gate; ADR 0003; Phase 4 complete

- **Primary source checked first:** Anthropic's *Demystifying evals for AI agents*, section
  "Capability vs. regression evals": regression evals "should have a nearly 100% pass rate" and
  catch backsliding. The lesson's primary-source task asks how `benchmark-v1` carries audit's known
  failure at 19 of 20; the answer is the per-seed baseline.
- **Lab `16-benchmark`, part three:** `tasks/benchmark-v1.json` (0025's four tasks, audit on 0026's
  9 : 1 recordings); `benchmarkHash` (sha256 over the task file and each recording, CRLF read as LF,
  because `core.autocrlf` is true here); strict, clock-free `BaselineSchema` keeping failed trials by
  seed and grader plus the ADR path; pure `gate` (refusals `benchmark_changed`, `counts_changed`,
  `tasks_changed`, `regression`; fixed failures reported, baseline unmoved); `promote` (ADR status
  line accepted and naming the hash, then ten consecutive clean runs with identical bytes);
  `dropsThePackAfter(limit)`, kept out of `DEFECTS` because 0025's suite expects each of those to
  fail on one pass. `pnpm gate`, `--defect`, `--promote --adr`.
- **Design decisions:** the baseline compares seed by seed, not by count, because seeds pair trials
  on the fake (a swap at 19 of 20 is refused). The promotion rule guards the course's choice of
  baseline; on a fake, "consecutive clean runs" can only test that the harness repeats itself, so the
  planted defect is one that leaks state across runs. The lesson says so, and gives pass^10 = 0.362
  from 0026's 4,000 trials as the number a live promotion would face.
- **User decision:** ADR 0003 (freeze `benchmark-v1`; the real loop's scorecard is its baseline;
  Phase 5 answers to it; Phase 6 does not open on it) accepted 2026-10-31 when asked. Before that, a
  promotion with the ADR at *proposed* was refused at 0 runs; this is in the lesson.
- **Measured** (zod 4.4.3, vitest 3.2.7, tsx 4.23.1, Node 22.14.0, Windows 11): real loop passes
  (audit 19 of 20, seed 4); `ignores-approval-list` 20 regressions, `ignores-call-cap` 20,
  `drops-the-pack` 60, each on its own task; hand edit of lab 07 `gateToolCall` (held → auto) the
  same 20 as the first, restored; weight 9 → 3 refused as `benchmark_changed` before any trial;
  `drops-the-pack-after-200` passes one gate run, promotion refused after 2 clean runs; real loop
  promoted after 10 runs, about 20 s through `pnpm gate` (about 12 s in one process). Baseline 764 bytes.
- **TDD, red captured:** 18 tests written first; red run: the file failed to load (no
  `benchmark.ts`). Two failed until the baseline was promoted, as intended. Mutation checks, six,
  each killed (1 / 3 / 1 / 1 / 1 / 2 failing tests), each restored.
- **Totals:** lab 16 67 tests (27 + 21 + 19); lab 15 26, lab 14 56, lab 13 107, lab 12 74,
  exercise 11 21, exercise 10 32, exercise 08 29, all green; `pnpm -r typecheck` passes. Labs 07,
  12, 14 unchanged.
- **Prose:** "harness" is a banned word for the linter, so the lesson says "the benchmark code and the
  loop". Five new Technical Names: benchmark, baseline, regression, regression gate, promotion.
  III.5: no collision table; "gate" keeps one meaning (a check that refuses a move), and the
  regression gate is taught from `gateToolCall` (III.6). III.1: no network; the baseline's bytes are
  shown. Linter 0 errors, 0 warnings on the lesson, map and term notes. Judged: SENT-2, SENT-3,
  PARA-2, PARA-4 to PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14, BAN-18; lab steps
  against 20 words.
- **Recall debt, unchanged and growing:** say-it answers for lessons 0016 to 0026 are not in the
  repo. No promotions of glossary terms.
- Bookkeeping: ROADMAP row 0027 ✅, Phase 4 *complete, 6 of 6*, exit criterion marked met;
  module graph synced (R27 ✅, gate node, S9 row).

### What the two-axis review caught, and what I did about it

- **Spec, a wrong number:** the baseline is 764 bytes, not 730. The 730 came from a scratch run whose
  ADR path was shorter. Corrected everywhere.
- **Both, promotion time:** ADR said 12 s, the rest 20 s. Both are true (in-process vs `pnpm gate`
  with `tsx` start-up); the ADR now gives both.
- **Standards, Article V.1:** every correct quiz option was the only one with a comma clause, and
  Q1's was shortest. Distractors rewritten with comma clauses; lengths 55–64.
- **Spec, "signed":** the lesson now says "accepted ADR" for the course and explains that the
  signature is the status line the user set. "Signed" stays only when quoting the Hermes README.
- **Spec, Phase 6 and "score drops below":** recorded in the ROADMAP row as departures. The baseline
  names the four tasks a live run must score; the gate refuses a new failure even at the same count.
- **Standards, III.9:** `promotion.md` said Hermes "promotes … the same way" in the present tense.
  Now "plans", graded illustrative only. Mission callout now names the boundary-check thread plainly.
- **Standards, bugs:** an `--adr` path the baseline schema cannot record (e.g. `./docs/...`) crashed
  on run 1 with a ZodError; `promote` and `pnpm gate` now refuse it first (test added, seen green
  after the fix; it would have thrown before). A byte mismatch with unchanged baseline fields gave an
  empty reason; it now says "the scorecard bytes". The task file is admitted before hashing, so a
  broken file is a usage error. The three hash comparisons share `checkBenchmark`.
- **README:** stale "no gate: lesson 0027" line replaced.
- **Judged and kept:** the real promotion ran with no prior baseline, so its clean runs tested
  same bytes only; the regression half is shown by `drops-the-pack-after-200` and the tests, and the
  lesson's table says which is which. `{ task, seed, grader }` recurs (possible Data Clump), kept as
  plain objects to match 0026's `TrialRun`. `pnpm gate` hard-codes `benchmark-v1`; ADR 0003 says a v2
  adds its name. Phase 4 marked complete because 0027 was its last row.
- After the fixes: lab 16 67 tests, `tsc` clean, lesson 0 errors and 0 warnings at 1,844 words.

## Update 2026-10-31 — glossary gaps closed; reference notes get a `first_used` field

User asked to complete the glossary for missing terms. Mechanical checks first found **no** gap of the
expected kind: every `<dfn>` in all 29 lessons has a note, every `[[wikilink]]` in `wiki/`,
`learning-records/` and `lessons/` resolves, and every promotion a learning record claims is reflected
in the note's status. The user then chose four smaller gaps, all done:

- **Five reference notes** for words the 0019–0027 study notes rely on with no note: [[cost-report]],
  [[budget-alert]] (0022), [[langgraph-js]], [[interrupt]] (0020), [[opentelemetry]] (0023). Facts taken
  from the lessons and their version pins. All lint 0/0.
- **They carry `lesson: ""` on purpose.** The linter's TERM-1 asks a lesson for a `<dfn>` of every term
  registered to it, and BUDGET-terms counts them. Registering "cost report" to 0022 would have failed a
  shipped lesson. Lessons 0001, 0020, 0022, 0023 re-linted after the change: all pass, 0 errors.
- **New frontmatter field `first_used`** (reference notes only) names the lesson that first uses the
  word. Added to the five new notes and to the seven demoted notes (all `"0001"`), which fixes the empty
  Lesson column flagged as an accepted side effect on 2026-08-17. GLOSSARY.md: the All-terms view shows
  `choice(lesson, lesson, first_used)`, *Awaiting promotion* now excludes `lesson: ""`, and a new
  *Reference notes* view lists them. Schema table documents the field. The 2026-08-17 house-rule
  sentence (29 words, SENT-1) was split while there; GLOSSARY.md now lints 0 errors.
- **Map-note term lists:** 0005 now lists [[discriminated-union]] and 0006 lists [[model-gateway]], both
  moved there on 2026-08-16 without the map line being updated. Three other diff hits were false alarms:
  0003's list wraps two lines, 0006a uses a table, and 0016/0023 label their extras as reprise.
- **Six missing study notes** written in the 0019–0027 reconstructed format: records 0028–0033 for
  lessons 0002, 0006a, 0006b, 0016, 0017, 0018. Same caveat as the others: nothing rerun, recall not
  assessed, no promotions.
- **Judged, not measured:** the linter does not check `NOTES.md` or learning records (Article VIII.7).
  DataView queries not rendered in Obsidian this session; `choice()` and truthiness of `""` are per
  DataView's documented semantics.

## Update 2026-12-10 — pinned local Qwen route, infrastructure and evidence blockers

The owner asked to implement `PLAN.md`, then resume from the existing changes.
The root proposal remains unchanged; local tracking is
`.scratch/qwen-local-route/PLAN.md` and `STATUS.md`.

- **Governance:** ADR 0004 accepts local-only live runs from Phase 5, Qwen Code
  SDK as the candidate, Qwen3.8-27B as the baseline profile, and Qwen-Agent as
  reference only. ADR 0005 remains proposed: the owner-selected new-failure
  frequency and real series are still required. ROADMAP and module graph
  agree on the new sequence. Phase 4 is not reopened; Phase 6 stays gated,
  with the larger-profile rerun rule.
- **Lab 17:** `OpenAICompatGateway` implements the unchanged lab 07 port.
  Streaming SSE, JSON-string tool arguments, tool-result prefix, boundary
  parsing, cancellation, strict recording/replay, and credential-free wire
  capture are covered offline. Trace profile/timing lines are optional for old
  recordings; the walker skips metadata without losing original line numbers.
  Local API spend is $0. GPU-busy sampling is opt-in and labeled as a sampled,
  device-wide estimate; absent/failed instrumentation yields null.
- **Live benchmark infrastructure:** lab 16 `runTrials` gains an opt-in trial
  runner; its default seeded-fake behavior and frozen files are untouched.
  Lab 17 records each trial and writes `series.json`, profile provenance,
  protocol counts, token counts, unknown-usage counts, wall time and GPU time.
  A separate live gate uses Wilson intervals and grader failure modes, never
  seed pairing. `live-gate --promote` requires three distinct files, an
  explicit frequency, accepted ADR text with both hashes, and a new output
  file. The owner must still verify consecutive execution.
- **Read-only workstation verification:** `/props` confirmed
  `b13070-b40e0def7`, 131072 context, the Qwen3.8 filename, one slot and template
  SHA256 `12827f24b742ea4e80cdc12dbcf9622227056b9f797252a3149263d4f9aaadce`.
  The checked-in profile chooses temperature 0, top-p 1, top-k 0, min-p 0,
  seed 42, sent on each request. The GGUF checksum and qualification figures
  come from `~/AI/profiles/local-qwen38.env`, not a repeated full qualification.
  The CLI preflight verifies the public runtime metadata and refuses a busy
  slot. No server was started, stopped or reconfigured.
- **Blockers:** the frozen benchmark references original trace files absent
  from this checkout; their exact bytes are hashed, so they were not
  regenerated. The local server's sole slot was busy during inspection, so
  no inference was submitted. Real wire fixtures, slot-release verification,
  live series/promotion, SDK evaluation and ADR 0006 remain pending.
- **Verification:** 38 lab 17 tests and 9 new lab 16 tests pass. Typechecks for
  labs 08/11/12/14/16/17 pass. Frozen-lockfile installation passes. The original
  regression suites were run both here and from a separate untouched `HEAD`
  snapshot: labs 08 and 11 pass 29 and 21 tests; lab 12 has 66 passes/8
  failures; lab 14 has 9 passes/47 failures; lab 16 has 10 original passes/9
  failures plus two fixture-dependent collection errors. Original failure
  signatures match exactly; no new regression signature. Logs:
  `/tmp/opencode/qwen-before-tests.log` and `/tmp/opencode/qwen-final-tests.log`.
- **Lesson cadence:** no new lesson HTML or glossary promotions were authored.
  Lesson 0028 is still next, not shipped. The lesson linter was not run because
  no lesson was authored. SDK interfaces and adoption were not claimed
  verified without the prerequisite live evaluation.

## Update 2026-12-16 — constitution amended: Article IX, meta-lesson summaries

The user asked to promote Graphify and Archify to lesson governance tools through a skill that builds
meta-lesson summaries (spec `.scratch/meta-lesson-summaries/spec.md`, tickets 01–08, branch
`meta-lesson-summaries`). This update records the amendment and why.

- **Why:** a hand-made LangGraph explainer (2026-12-11, `graphify-out/explainers/`) showed a topic spread
  over lessons 0017–0021 could be collected on one page. Nothing checked its scope, phases, terms or
  status labels, it could not be rebuilt on request, and neither tool had standing in the constitution.
- **What changed in CLAUDE.md:** a new Article IX defines a summary. Graphify is the authority for
  structure, and Archify for rendering and delivery checks. It states the scope rule (shipped lessons,
  their labs, cited ADRs), the phase rule (one phase per chapter), the 5–30 panel range and the glossary
  rule (registry only, no new Technical Names). Lessons stay the primary teaching unit: a summary takes
  no roadmap row and is no evidence for learning records or promotions. The governing-documents table
  gains a `summaries/` row, and Article VIII.7 now names summary drafts and hubs as course material.
- **What it displaces (Article VII):** summaries are exempt from Article II and from the 2,000-word
  budget. The panel range replaces the word budget, and Archify's four diagrams per chapter replace the
  one-to-three diagram budget. Article III.7, Article III.9 and the rest of Article VIII still bind.
  One step is added to lesson bookkeeping (Article I.5): run `stale` after each status flip. No shipped
  lesson was edited.
- **Built:** `tools/meta-summary.mjs` (`plan`, `check`, `hub`, `stale`), the `meta-summary` skill, and the
  first summary at `summaries/langgraph-orchestration/` (3 chapters, 11 panels, all phase 3). The
  `lesson-authoring` skill now runs `stale` after each status flip.
- **User decisions on the way:** panels are whole graph units with stable ids, and the panel count is a
  target. "accepted" stays a status label. Long term-note first sentences are left as they are. Links
  between panels live in the hub only, because Archify 3.3.5 refuses relative links in drafts.
- **Open:** the registry alias "strict" (TypeScript strict mode) collides with "a strict Zod parse" in
  the summary. No browser or visual review of the summary pages has been done. The pre-system label
  on the hand-made explainer is in untracked `graphify-out/`, so it exists on this machine only.

## Update 2026-12-16 — lesson 0028 shipped: the local gateway; Phase 5 opens

- **User decision:** asked before any live call. The user approved starting
  `llama-qwen38.service`, capturing fixtures, then stopping it. The GPU was idle
  and neither llama service was running. Both were inactive again afterwards.
- **Capture:** new `17-local-gateway/src/capture-main.ts` (`pnpm capture
  --local-only`) runs the read-only preflight, then five exchanges: `plain`,
  `tool-ask` (lab 07's `graph_health`), `tool-answer`, `cancelled` (abort after
  200 progress chars, then poll `GET /slots`), `unauthorized`. Each writes
  `fixtures/wire/<name>.json` and `fixtures/replay/<name>.json`; refuses to
  overwrite. The absolute GGUF path in each frame's `model` field is replaced
  with the file name, using the exact path from `/props`.
- **Measured** (b13070-b40e0def7, Qwen3.8-27B UD-Q4_K_M, profile hash
  `sha256:e3ce54c6…`): plain 59/27 tokens, 912 ms; tool-ask `wants_tool`,
  354/70, 2,777 ms, 39 of 49 frames reasoning; tool-answer 417/50, "The atlas
  graph currently has 3 orphan nodes."; cancelled at 1,928 ms, partial text
  empty (all reasoning), slot idle 106 ms later after two busy polls (one
  sample); 401 in 1 ms. The last usage frame also carries llama.cpp `timings`,
  which the parse drops.
- **Found, fixed test-first:** `recordingFetch` marked a stream that the adapter
  read to `[DONE]` as incomplete, because the adapter cancels after `[DONE]`.
  Red seen, then fixed. The three wire files captured before the fix keep
  `"complete": false`; the lab README says so. Not re-captured.
- **Tests:** `tests/fixtures.test.ts`, 8 tests: each wire file served to the
  adapter in 512-byte pieces gives the recorded result; the request body equals
  the captured one; `ReplayGateway` refuses a changed call; the recorder fix.
  Seams were the lab's existing public ones (`complete()` with injected fetch,
  `ReplayGateway.complete()`); stated, not separately confirmed with the user.
  Mutations: reasoning removed from progress → cancelled replay fails;
  `tool_calls` → `completed` → tool-ask replay and one synthetic test fail.
  Both restored.
- **Primary source:** llama.cpp server README and source via Context7, master
  branch, 2026-12-16 (not b13070): chunk shapes, empty-`choices` usage chunk,
  `reasoning_content`, a closed connection cancels the running task.
- **Prose:** four new Technical Names: OpenAI-compatible API, model profile,
  slot, replay. III.5 collision table for "model" (four levels). III.2 layer
  table, Anthropic adapter vs local. Linter: lesson 0 errors 0 warnings at
  1,865 words; map and four term notes 0/0. Judged, not measured: SENT-2,
  SENT-3, PARA-2, PARA-4 to PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to
  BAN-14, BAN-18; lab steps against 20 words. The lesson's Anthropic column
  restates lessons 0004 and 0009; it was not re-verified live.
- **Totals:** lab 17 46 tests, typecheck clean. Workspace: labs 08/10/11 green;
  labs 12/13/14/15/16 fail only with ENOENT on the missing frozen traces (12:
  8, 14: 47, 16: 9, same as 2026-12-10; 13: 17 and 15: 26, not counted then,
  all ENOENT). The `node_modules/.bin` shims pointed at a deleted
  `/tmp/opencode` snapshot; `pnpm install --frozen-lockfile --force` fixed them.
- **`meta-summary stale`:** 0 stale of 4 summaries.
- Bookkeeping: ROADMAP row 0028 ✅, Phase 5 *1 of 4 shipped; 0029 next*;
  module graph synced; `.scratch/qwen-local-route/STATUS.md` item 5 done.
- **Recall debt:** say-it answers for lessons 0016 to 0027 are still not in
  the repo. No glossary promotions.

### What the two-axis review caught, and what I did about it

- **Standards, a wrong value:** the replay fixtures' `hash` held the profile
  hash, but in a recording `hash` names the benchmark. A capture runs no
  benchmark, so `RecordingSchema.hash` is now optional and the five replay files
  lost the field. No captured byte changed.
- **Standards, duplication:** the abort-after-N-characters listener existed in
  the capture and the test; now one `src/abort-after.ts`. `capture` takes an
  options object instead of positional `apiKey, 200`.
- **Spec, wrong excerpt:** the tool-ask frames showed `"We"` as the first
  reasoning delta; the file has `"The"`. The usage frame also dropped two
  non-repeating totals; the sentence now says so.
- **Both, III.2 / III.3 / III.4:** the layer table gains an errors-and-retries
  row; the no-SDK sentence is added; `RecordedCall` gets its declaration beside
  the value (wall time 2777.2, from the file).
- **Spec, IV.3:** the footer now discloses the three `"complete": false` wire
  files.
- **Standards, prose:** the "model" lead-in no longer talks about the word;
  two passives and "fails closed" rewritten; two passives in term notes.
- **Judged and kept:** the status table stays at the end of section 3, the
  same place as lesson 0027. Committing the 2026-12-10 route work (lab 16 live
  gate, ADR 0005, `PLAN.md`) is broader than the 0028 row; it was uncommitted
  and the lesson rests on parts of it, so the commit message says so. Unpinned
  `^` ranges for `tsx` and `typescript` in the workspace root predate this
  lesson. The `127.0.0.1:8081` literal repeats in three files; left.
- After the fixes: lab 17 46 tests, `tsc` clean; lesson 0 errors, 0 warnings
  at 1,932 words; map and term notes 0/0.

## Update 2026-12-16 — frozen recordings restored and tracked

- **Cause:** `hermes-sdk-lab/.gitignore` ignores `traces/`, so the recordings
  that `benchmark-v1` hashes existed only on the Windows workspace. This
  checkout had none, and labs 12–16 failed with ENOENT.
- **Fix, user decision:** track them. `tools/track-lab-recordings.ps1`
  force-stages every lab's `traces/` folder after checking the three hashed
  files exist. The user ran it on Windows and pushed `ebd0841` (seven files:
  four in lab 07, two in lab 11, one in lab 12).
- **Measured here (Linux):** `benchmarkHash` gives
  `sha256:22a1ae48ac33a776…`, equal to `baselines/benchmark-v1.json`, so LF
  storage did not change the hash. All lab suites pass: 08 29, 10 32, 11 21,
  12 74, 13 107, 14 56, 15 26, 16 76, 17 46. `pnpm gate` passes (audit 19 of
  20, the rest 20 of 20).
- **Lesson 0028 is not edited.** Its status table says the recordings are
  missing, which was true when it shipped; shipped lessons change only on
  request (Article VII).
- **Unblocks** lesson 0029's first step. Still needed: user feedback on 0028,
  a GPU window for three series, and the ADR 0005 frequency choice before
  promotion.

## Update 2026-12-16 — lesson 0029 shipped: the first live benchmark; ADR 0005 accepted

- **User decisions:** asked before any GPU use. The user approved starting
  `llama-qwen38.service`, running three series back to back, then stopping it,
  and chose the ADR 0005 new-failure frequency **0.05** before series 1 ran.
  After the series, the user chose "accept and promote". GPU was idle before
  (1–3% busy, 1.3 GB VRAM); the server is inactive again.
- **Run:** `pnpm live --local-only` three times into new folders under
  `~/AI/hermes-live/2026-12-16/` (outside the repo), 21:50–22:15, GPU busy file
  sampled. Preflight passed each time.
- **Measured** (b13070-b40e0def7, Qwen3.8-27B UD-Q4_K_M, profile
  `sha256:e3ce54c6…`, benchmark `sha256:22a1ae48…`): all three series identical.
  `capped-audit` 20/20; `audit`, `held-audit`, `grounded-audit` 0/20, each failing
  only `reports_tool_output`. Protocol validity 140/140 per series. 69,620
  tokens, 500.0/500.4/500.2 s wall, 482.7/483.4/483.4 sampled GPU s; no null
  GPU sample. Each task gave one reply text across all 60 of its trials.
- **Finding:** the replies state the tool's three numbers correctly but
  reformatted ("1,284 total nodes"); `reports_tool_output` requires the tool's
  output string word for word (lesson 0025's design), and the fake passed by
  copying it. Not changed: ADR 0005 forbids raising a rate by editing frozen
  tasks. A fact-reading grader is a new benchmark with a new hash, an open
  owner decision.
- **ADR 0005 accepted** with both hashes, 0.05, and the evidence paths;
  `pnpm live-gate --promote` wrote `16-benchmark/baselines/
  benchmark-v1.live-qwen38.json`. Series 2 and 3 pass `pnpm live-gate` against
  it. The fake baseline is untouched; `pnpm gate` still passes.
- **Evidence committed:** `17-local-gateway/evidence/2026-12-16/series-{1,2,3}.json`
  and `measurements-{1,2,3}.json` (scores and per-trial costs; no auth, no
  workstation paths, no model text). Recordings, wire, traces and artifacts
  stay outside the repo.
- **Tests:** `17-local-gateway/tests/live-evidence.test.ts`, 6 tests: hashes;
  the rule from series 1 at 0.05 passes all three series; the committed
  baseline equals that rule; two new failing runs are refused; the grader
  passes the fake reply and fails the live one. Red first (ENOENT before the
  evidence existed). Mutation: frequency 0.10 lets two new failures pass, and
  the refusal test fails; restored. Seam: lab 16's public `gate`/schemas and
  `GRADERS`; stated, not separately confirmed with the user.
- **Primary source:** NIST/SEMATECH e-Handbook 7.2.4.1, "Confidence
  intervals" (Wilson method), fetched 2026-12-16.
- **Prose:** three new Technical Names: series, protocol validity, confidence
  interval. III.5 collision table for `seed` (three fields). III.2 layer table,
  fake run vs live run. Linter: lesson 0 errors 0 warnings at 1,804 words; map
  and three term notes 0/0. Judged, not measured: SENT-2, SENT-3, PARA-2,
  PARA-4 to PARA-6, TERM-2, TERM-3, TERM-5, TERM-6, BAN-6 to BAN-14, BAN-18;
  lab steps against 20 words.
- **Totals:** labs 08 29, 10 32, 11 21, 12 74, 13 107, 14 56, 15 26, 16 76,
  17 52; typecheck clean for 07/12/14/16/17.
- **`meta-summary stale`:** 0 stale of 4 summaries.
- Bookkeeping: ROADMAP row 0029 ✅, Phase 5 *2 of 4 shipped; 0030 next*;
  module graph synced; lab 16/17 READMEs; `.scratch/qwen-local-route/STATUS.md`
  items 2, 4, 6 done.
- **Recall debt:** say-it answers for lessons 0016 to 0029 and feedback on
  0028 are still not in the repo. No glossary promotions.

## Update 2026-12-17 — lesson 0030 shipped: the Agent SDK, evaluated; live gate refused

- **User decisions:** `/implement lesson 0030`. Test seams confirmed before any
  test: (1) `sdkLoop(...).run` as a NamedLoop with a scripted query function;
  (2) a recording wire proxy judged by lab 17's parser; (3) `benchmark-v1`
  offline through the real bundled CLI against a local server serving lab 16's
  fake. GPU window: one series, approved; GPU idle before (1–3%, 0.63 GB VRAM),
  `llama-qwen38.service` started, then stopped and verified inactive.
- **Pin:** `@qwen-code/sdk` 0.1.56, bundled CLI 0.30.5, zod 4.4.3. Verified
  against installed `dist/index.d.ts`, Context7 docs, and wire captures.
- **Measured against a scripted server (CLI defaults):** first request 36,815
  bytes (15,047-char system prompt, 10 tools incl. `run_shell_command`,
  `write_file`); a hidden third "memory extraction" call after the result,
  not counted in result usage; no temperature/seed, max_tokens 32000; SDK MCP
  tools ran WITHOUT `canUseTool` unless a `permissions.ask` rule names them;
  `maxSessionTurns` exit code 53 with no result message; text + tool_use split
  into two assistant messages. Configured: 2,479 bytes, two calls, sampling on
  the wire. `strace` of the offline run: connects to 127.0.0.1 only (plus
  D-Bus, nscd). Usage-statistics destination is from the docs, not a capture.
- **Live series** (2026-12-17, ~10 min, same profile and benchmark hashes as
  0029): pass counts identical to lab 12 (`capped-audit` 20/20, others 0/20).
  Protocol 140/140; wire calls and tokens equal trace in all 80 trials.
  138,826 tokens vs lab 12's 69,620; 580.9 s wall; 493.4 sampled GPU s.
  **`pnpm live-gate` REFUSED**: `new_failure:grounded-audit:ends_as_expected`,
  `new_failure:grounded-audit:within_ceiling`. Every grounded trial 2,099–2,201
  tokens over the 2,000 ceiling, so lab 18 ended it `over_budget`. Cause: the
  CLI's added text (first grounded call 871 vs 390 input tokens). Not tuned
  away: that would change the comparison, and ADR 0005 forbids editing tasks.
- **Finding for ADR 0006:** a held call cannot park inside an SDK session; the
  wrapper ends `retry_later`, never auto-approves. Ceiling and deadline act
  after a call, by abort. No per-call start time in the trace. The proxy
  buffers, so the CLI gets no streaming.
- **Evidence committed:** `18-agent-sdk/evidence/2026-12-17/series-1.json`,
  `measurements-1.json` (no paths, auth or model text). Recordings, traces,
  artifacts stay under `~/AI/hermes-live/2026-12-17/`.
- **Red/green:** seam 1 tests red first (canUseTool unwired; ceiling; extra
  tool; pack; no_evidence; split reply). The capped-audit (code 53) test
  passed on first run because the branch was written before the test: a
  check, not red-first. Seam 3 was red (11 wire vs 7 reply lines), which found
  the split-message behaviour. `live-evidence.test.ts` written after the data.
- **Prose:** three new Technical Names: agent SDK, system prompt, recording
  proxy. III.3 signature table, III.4 `SDKAssistantMessage` beside a live
  value, III.5 collision table for "message", III.2 defaults-vs-fix table.
  Linter: lesson 0 errors, 1 warning (SENT-6 "held job cannot park inside",
  judged a verb phrase) at 1,807 words; map and three term notes 0/0. Judged,
  not measured: SENT-2, SENT-3, PARA-2, PARA-4 to PARA-6, TERM-2, TERM-3,
  TERM-5, TERM-6, BAN-6 to BAN-14, BAN-18; lab steps against 20 words.
- **Totals:** labs 08 29, 10 32, 11 21, 12 74, 13 107, 14 56, 15 26, 16 76,
  17 52, 18 21 (22 after review); typecheck clean for 07/12/14/16/17/18; frozen install passes.
- **`meta-summary stale`:** 0 stale of 4 summaries.
- Bookkeeping: ROADMAP row 0030 ✅, Phase 5 *3 of 4 shipped; 0031 next*, SDK
  pin recorded; module graph synced; lab 18 README;
  `.scratch/qwen-local-route/STATUS.md` item 7 done.
- **Recall debt:** say-it answers for lessons 0016 to 0030 still not in the
  repo. No glossary promotions.
- **Code review (two axes, after b393422), fixes on top:**
  - Bug: `wire-proxy.ts` never stopped the GPU meter and never recorded the
    call when the upstream fetch threw, so `protocol.total` could undercount.
    Red first (new test, meter started 1, stopped 0), then fixed. A test
    cleanup hang (`o.server?.close(r)` with no server) fixed too. The live
    series had no transport failure, so the committed evidence is unchanged.
  - `pnpm-workspace.yaml`'s `minimumReleaseAgeExclude` for
    `@qwen-code/sdk@0.1.56` now carries a teaching comment (Article I.4): the
    version was published 2026-12-17 02:19 UTC, the same day.
  - Lesson: the status table no longer calls parking "planned" (the lesson
    shows it is not possible); one row now says ADR 0006 decides with that
    known. Added an abridged live first request and the proxy's recorded
    parse (III.1). Footer discloses that 871/390 first-call input tokens come
    from recordings outside the repo, not committed measurements.
  - "Run lab 12 tests" is read narrowly and now says so in ROADMAP: lab 12's
    grades are the offline oracle and its 74 tests pass; its parking tests
    were not ported, because the SDK loop cannot park.
  - Tidy: one `LOOP_NAME` constant, orphaned `canUseTool` doc moved, one
    `gateToolCall` per call, `for await` indented, live-main literals named.
  - Left standing (judgement): `sdkLoop.run` is long (~175 lines); the
    measurement row is an inline type. Not split in this lesson.
- **2026-12-17 — first-call evidence committed for lesson 0030.** Owner asked
  to back the 871/390 claim. `18-agent-sdk/evidence/2026-12-17/call-usage-1.json`
  holds per-call [input, output] tokens for every trial of the SDK series and
  of lesson 0029's series 1 (lab 12 loop), read from reply usage in the
  recordings under `~/AI/hermes-live/`; no prompts or model output. Every
  trial's sum equals the committed per-trial total (140/140 each side). SDK
  first grounded-audit calls are 867–873 input tokens (seed 1: 871); lab 12's
  are 390 in all 20. Two tests in `live-evidence.test.ts` pin this; lab 18
  24/24 pass, typecheck clean. The shipped lesson footer still says the
  counts are not committed; not edited (Article VII: retro-edit on request).

## Update 2026-12-17 — lesson 0031 shipped: adopt, wrap, or keep; ADR 0006 accepted; Phase 5 complete

- **User decisions:** `/implement lesson 0031 Adopt, Wrap, or Keep`. After two
  spikes, the user chose (1) ADR 0006 = keep all seven jobs, keep `NamedLoop`
  as the plug-in point and lab 18 as the test bench; (2) seams = real-CLI
  offline probes + a `/proc` process finder + an exit test on the live gate;
  (3) record the orphaned-CLI leak, do not fix it in `sdkLoop`. No GPU used.
- **Why probes, not just the 0030 numbers:** lesson 0030 said a held call
  "cannot park", but the installed `dist/index.d.ts` declares `resume` and
  `Query.continueLastTurn()`. The claim was reasoning, not a measurement. The
  deadline row in 0030 also had no measurement of the model server's side.
- **Probe 1, park** (`park-probe.test.ts`, CLI 0.30.5, scripted server):
  `held-audit` through `sdkLoop`, park set, no operator → `retry_later`, 1
  reply line in the trace, **2 calls** at the server; the second carries
  `[Operation Cancelled] Reason: Error: Input closed`. Spikes: the same extra
  call after deny + `interrupt: true` and after an abort while `canUseTool`
  waits. Session file `.qwen/projects/<folder>/chats/<id>.jsonl` records the
  call `cancelled`/`not_started`, then the model's reply. `resume` with an
  approving `canUseTool`: tool ran 0, asked 0, the model was asked again.
  `continueLastTurn()` → `{accepted:false, interruption:"none"}`; with an empty
  prompt it then hung 60 s on `streamClose` (spike), so the test keeps the
  input open and aborts.
- **Probe 2, deadline** (`deadline-probe.test.ts`): 4,000 ms deadline in a
  never-ending stream → `out_of_time` at ~4.0 s, but the CLI process was no
  longer a child of the test process (reparented to the user's systemd) and
  the request stayed open: no disconnect in 60 s (one hand run); the test
  watches 5 s. Orphans from the spikes, with a `systemd-inhibit ... sleep
  infinity` child each, were found and killed by PID (all mine). Trial edit:
  `stopProcesses(home)` in `sdkLoop`'s `finally` → disconnect at 4,023 ms and
  the probe's assertion fails (mutation check), then reverted.
- **Red/green:** `cli-processes.test.ts` red first (module missing), then
  green. The two probe files and `adr-0006.test.ts` pin measured third-party
  behaviour and committed evidence: they passed on first run, so they are
  checks, not red-first. The deadline probe was shown able to fail by the
  mutation above; the park probe was not mutated.
- **Measured for the ADR:** `sdk-loop.ts` 178 code lines; bundled CLI 89 MB;
  lockfile `packages:` entries 156 → 237 since `64ab0b9` (81, many optional
  platform packages). Context7 (`/qwenlm/qwen-code`) confirms `resume` and
  `sessionId` as documented.
- **ADR 0006** `docs/adr/0006-keep-the-loop-measure-the-sdk.md`, accepted.
  Records that lesson 0030's footer (871/390 "not committed") is out of date;
  0030 not edited (Article VII).
- **Prose:** two new Technical Names: session file, orphan process. Adopt /
  wrap / keep kept as ordinary words defined in one table (ADR 0001 pattern).
  III.3 signature table for `resume`/`continueLastTurn`, III.4
  `ToolResultLine` beside a recorded value, III.5 collision table for
  "resume", III.2 layer table for the deadline, III.1 the second wire request.
  Linter: lesson 0 errors 0 warnings at 1,892 words; map 0 errors, 1 warning
  (SENT-6 "held job cannot park", judged a verb phrase); two term notes 0/0.
  `course-module-graph.md` fails SENT-1 at line 89, a sentence this session
  did not write (fails identically before the edit). Judged, not measured:
  SENT-2, SENT-3, PARA-2, PARA-4 to PARA-6, TERM-2, TERM-3, TERM-5, TERM-6,
  BAN-6 to BAN-14, BAN-18; lab steps against 20 words. "harness" replaced by
  "test bench" (banned word).
- **Totals:** lab 18 34 tests (10 new: 3 process finder, 4 park, 1 deadline,
  2 exit), typecheck clean. Full workspace run (`pnpm -r test`): labs 08 29,
  10 32, 11 21, 12 74, 13 107, 14 56, 15 26, 16 76, 17 52, 18 34; all pass,
  and no CLI process was left running afterwards.
- **`meta-summary stale`:** 0 stale of 4 summaries.
- Bookkeeping: ROADMAP row 0031 ✅, Phase 5 *✅ 4 of 4; exit met*, SDK pin
  line and exit criteria updated; module graph synced; lab 18 README;
  `.scratch/qwen-local-route/STATUS.md` item 8 done. Also committed: the
  previous session's uncommitted edit to ROADMAP row 0030, which made the row
  render as a link by removing bold, quotes and a bare `>`. That changed wording
  in a shipped row ("> 2,000" became "over the 2,000", the "Lab 12 tests"
  sentence was reworded); the facts are unchanged.
- **Recall debt:** say-it answers for lessons 0016 to 0031 still not in the
  repo. No glossary promotions.
- **Code review (two axes, after def8ad7), fixes on top:**
  - Spec: four claims were cited to tests that did not pin them. Now pinned:
    the session file's `tool_result` line equals `{callId, status: "cancelled",
    executionStatus: "not_started"}` and the last line holds the unseen reply;
    `continueLastTurn()` equals the full reply incl. `interruption: "none"`;
    the deadline probe asserts the CLI's parent is not the test process, that
    the server wrote 10+ more frames after the stop, and an end within 500 ms
    of the deadline (was 2,000). All pass on the real CLI; no process left.
  - Spec: the "Met" line in ROADMAP and ADR 0006's "Answers" now say which
    jobs rest on live series (loop, budgets), on offline probes (permissions,
    deadline, trace) and on lesson 0030 plus code reading (tools, evidence).
    The exit test is disclosed as expected by construction: the live baseline
    was promoted from the same three lab 12 series; the SDK refusal is the
    informative half (ADR, ROADMAP, lesson footer).
  - Spec: the NOTES line above misdescribed the row-0030 edit as a link fix
    only; corrected.
  - Standards: shared `UNUSED_GATEWAY`, `sleep`, `jobFolders()` moved into
    `tests/probe-server.ts`; `sessionIdOf` named; waits named
    (`AFTER_STOP_MS`, `SPAWN_MS`, `EXIT_MS`, `CLOSE_MS`); `as Reply` became
    `satisfies Reply`; the `as unknown as string` prompt cast was not needed
    and is gone. Status-table label set back to the fixed word "planned".
  - Left standing (judgement): the status table sits in §4, before the lab,
    as in lesson 0030. `stopProcesses` is exported from `src/` but used only
    by tests, by the user's "record only" decision.
  - Design hook: two `side-tab` findings on the shared `.callout`
    (`assets/course.css`) suppressed for this lesson's file only, as for 0030.

## Workspace conventions

*(Kept for history and detail; where anything below conflicts with CLAUDE.md — the constitution since 2026-07-25 — CLAUDE.md wins.)*
- Lessons: `lessons/NNNN-name.html`, linked to `../assets/course.css` + `../assets/quiz.js`.
- Glossary wiki: one note per term in `wiki/terms/<slug>.md`. Frontmatter: `term`, `aliases`, `type: glossary-term`, `lesson` (zero-padded string), `phase`, `category` (`protocol` / `sdk-layer` / `type-system` / `validation` / `hermes`), `status` (`introduced` → `demonstrated`), `introduced` / `demonstrated` dates, `tags` (= `glossary` + category; drives graph color groups in `.obsidian/graph.json`). Body: definition, lesson context, Hermes relevance, `[[related]]` links. Full schema and DataView indexes: `wiki/GLOSSARY.md`.
- Per-lesson wiki map: `wiki/lessons/lesson-NNNN-<short-name>.md` (`type: lesson-map`) — links the lesson's term cluster, holds its Mermaid diagrams in markdown form, DataView table of the lesson's terms. **Authoring a new lesson now includes:** its lesson-map note + term notes at `status: introduced` + at least one supplementary Mermaid diagram in the HTML.
- Mermaid in HTML lessons: add `<script src="../assets/vendor/mermaid.min.js" defer></script>` and `<script src="../assets/mermaid-init.js" defer></script>` to the head; mark diagrams up as `<figure class="diagram"><pre class="mermaid">…</pre><figcaption>…</figcaption></figure>`. Wiki notes use plain ```mermaid fences — Obsidian renders them natively.
- Assets are reusable components — check `assets/` before authoring anything new.
- Hermes OS background lives at `C:\Code\Hermes OS\.scratch` (PRDs, grill decisions, wave issues).

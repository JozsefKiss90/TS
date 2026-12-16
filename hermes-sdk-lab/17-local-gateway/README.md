# Lab 17 — the local gateway (lesson 0028)

Lesson 0028, *The Local Gateway*, teaches this lab. It covers the adapter, the
five live fixtures and replay. The benchmark runner below belongs to lesson
0029 and has not run live.

```sh
pnpm --filter 17-local-gateway test        # 46 tests, offline
pnpm --filter 17-local-gateway typecheck
```

The adapter implements lab 07's unchanged `ModelGateway`. Native fetch sends
`POST /v1/chat/completions`, bearer auth, `stream: true`, and
`stream_options: {include_usage:true}`. It accepts literal HTTP loopback
addresses only, refuses redirects, and never retries or falls back to cloud.
Tools use JSON-string arguments. Each result gets its own tool message;
failed content begins `[tool_error] `. Unknown tool names, malformed arguments,
missing usage, unsupported finish reasons and truncated SSE fail closed.

Wire shapes were checked against llama.cpp's primary server documentation
on 2026-12-10 and again on 2026-12-16 (master branch). `tests/gateway.test.ts`
uses synthetic wire samples. `tests/fixtures.test.ts` uses real bytes from
build `b13070-b40e0def7`, described next.

## Live fixtures (lesson 0028)

`fixtures/` holds five exchanges captured on 2026-12-16 from `llama-server`
`b13070-b40e0def7`, Qwen3.8-27B `UD-Q4_K_M`, profile
`profiles/local-qwen38.json`:

| Fixture | Live result |
|---|---|
| `plain` | completed, "ready", 59 input / 27 output tokens, 912 ms |
| `tool-ask` | `wants_tool`, one `graph_health` call, 354 / 70 tokens, 2,777 ms |
| `tool-answer` | completed, "The atlas graph currently has 3 orphan nodes.", 417 / 50 |
| `cancelled` | aborted after 200 progress chars (all reasoning), empty partial text; slot idle 106 ms later, two busy polls |
| `unauthorized` | rejected, HTTP 401, 1 ms |

Each has `fixtures/wire/<name>.json` (the bytes the adapter read, no auth
header) and `fixtures/replay/<name>.json` (the port-level recording).
`capture-summary.json` holds the figures above. `tests/fixtures.test.ts`
serves each wire file to the adapter in 512-byte pieces and expects the
recorded result; it also checks that `ReplayGateway` refuses a changed call.

Two edits and one known flag:

- The capture replaced the absolute GGUF path in each frame's `model` field
  with the file name. Nothing else in the bytes changed.
- The wire files for `plain`, `tool-ask` and `tool-answer` say
  `"complete": false`, although each ends with `data: [DONE]`. They were
  captured before `recordingFetch` learned that a stream cancelled after
  `[DONE]` is complete. The files were left as captured.

To recapture, start the server, delete `fixtures/`, and run:

```sh
systemctl --user start llama-qwen38.service
LLAMA_API_KEY_FILE="$HOME/.config/llama/api-key" pnpm --filter 17-local-gateway capture --local-only
systemctl --user stop llama-qwen38.service
```

The capture runs the same read-only preflight as the live runner and refuses a
busy slot. New captures give new token counts and text, so the fixture tests'
expected values change with them.

## Opt-in live benchmark (lesson 0029)

Restore the original frozen traces first. Do not generate replacements:
`benchmark-v1` hashes their exact bytes. The live runner checks that hash before
making any request.

The pinned profile is `profiles/local-qwen38.json`. Its full runtime build and
template hash were checked using read-only `/props` on 2026-12-10.
Its zero-temperature sampling and seed are chosen benchmark request settings,
not claims about the server's defaults.

A JSON `ModelProfileSchema` value has these fields:
`id`, `model`, `ggufSha256`, `quant`, `runtimeBuild`, `chatTemplateSha256`,
`contextTokens`, `sampling` (`temperature`, `topP`, `topK`, `minP`), and `seed`.
Hashes include the `sha256:` prefix. All fields are required; there are no
invented template hashes. ADR 0004 records the known external profile pins.

The CLI checks build, template, context, model filename and the single idle slot
before inference. It cannot attest a running server's GGUF checksum.
Start the server separately with `--jinja -np 1`,
`--host 127.0.0.1`, `--api-key-file`, fixed seed and benchmark temperature zero.
Do not run other models or workloads during measurement.

```sh
LLAMA_API_KEY_FILE="$HOME/.config/llama/api-key" \
GPU_BUSY_FILE="/sys/bus/pci/devices/0000:03:00.0/gpu_busy_percent" \
  pnpm --filter 17-local-gateway live --local-only \
  ./profiles/local-qwen38.json /tmp/opencode/new-live-series
```

Output directories must be new. Every task runs 20 times, sequentially, with
k=4 through lab 16's `runTrials` and lab 12's unchanged interpreter.
The profile seed is fixed; trial numbers identify recordings, not deterministic
live inference. The output includes:

- `profile.json`: benchmark/profile hashes and “model measurement” label.
- `trials.json`: pass rate and pass^4 per task.
- `series.json`: input to the live gate/promotion, with protocol totals.
- `measurements.json`: tokens, wall time, invocation/protocol counts, recording
  path per trial. Failed requests count against protocol validity.
- `recordings/*.json`: requests and gateway outcomes, including failures.
  `ReplayGateway` replays these offline with strict request matching.
- `wire/*.json` (CLI): response SSE bytes, HTTP status, content type and request
  body, without authorization headers; cancelled captures are marked incomplete.
- Trace and landed artifacts, using the $0 local API price row.

Recordings omit auth but contain prompts, model output and tool data. Treat
them as potentially sensitive; generated series belong outside tracked source.

## Limits and remaining evidence

`GPU_BUSY_FILE` enables 100 ms device-busy sampling integrated over each call.
The resulting GPU-seconds are a sampled estimate, include other GPU users and
carry the `sampled_device_busy` label. Without instrumentation, or when any
sample fails, GPU time is `null`, never wall time relabeled as GPU-seconds.
Token counts exclude unreported usage on failed/aborted calls; the explicit
`unreportedUsageCalls` count prevents interpreting that omission as zero spend.
OpenAI-compatible prompt usage arrives at the end, not at the start; progress
can enforce deadlines and estimate output spend but cannot know prompt tokens
up front. The server's max-token limit remains in force.

Real fixtures now cover a plain answer, a tool ask and answer, 401 and a
cancelled stream, with one slot-release sample. Malformed arguments, an
unknown tool and context overflow are still covered by synthetic tests only.

ADR 0005's proposed `gate` and `promoteLive` live in lab 16's
`src/live-baseline.ts`, separately from the fake's seed-paired gate. Supply
three series with unchanged hashes and an explicit new-failure frequency.
Promotion requires accepted ADR text naming both hashes. The explicit lab 16
`live-gate --promote` command can write a new baseline, never overwrite one.
Do not create `benchmark-v1.live-qwen38.json` until actual evidence and owner
acceptance exist. See lab 16's README for commands.

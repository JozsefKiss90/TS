# 18 · The Agent SDK, evaluated (lesson 0030)

`@qwen-code/sdk` **0.1.56** (bundled Qwen Code CLI **0.30.5**) behind lab 16's
`NamedLoop`. `query()` starts the CLI as a child process; the CLI runs the
tool loop and calls the model over HTTP itself. Lab 07's `ModelGateway` port
is bypassed, so this lab measures on the wire instead.

| File | What it does |
|---|---|
| `src/sdk-settings.ts` | One job's `settings.json`: usage statistics off, memory off, sampling pinned to the profile, held tools as `permissions.ask` rules |
| `src/sdk-loop.ts` | `sdkLoop(deps)`: lab 07's tools over an in-process MCP server, `canUseTool` → `gateToolCall`, ceiling and deadline by abort, lab 07 trace lines from the SDK's messages |
| `src/wire-proxy.ts` | `startWireProxy`: forwards every request unchanged, keeps each model call, judges the reply bytes with lab 17's parser |
| `src/gateway-server.ts` | Serves any `ModelGateway` as an OpenAI-compatible endpoint, so the real CLI can run on lab 16's seeded fake |
| `src/live-trials.ts`, `src/live-main.ts` | One live `benchmark-v1` series (n = 20, k = 4) in lab 16's `LiveSeriesSchema` shape |

## Run

```bash
pnpm --filter 18-agent-sdk test        # offline: no GPU, no network beyond 127.0.0.1
pnpm --filter 18-agent-sdk typecheck
```

`tests/offline-benchmark.test.ts` runs `benchmark-v1` through the **real
bundled CLI**, with lab 16's seeded fake behind a local server and the
recording proxy in between. Its oracle is lab 12's loop on the same replies.

One live series (GPU, needs the owner's approval and an idle slot):

```bash
systemctl --user start llama-qwen38.service
LLAMA_API_KEY_FILE="$HOME/.config/llama/api-key" \
GPU_BUSY_FILE="/sys/bus/pci/devices/0000:03:00.0/gpu_busy_percent" \
pnpm --filter 18-agent-sdk live --local-only ../17-local-gateway/profiles/local-qwen38.json <new-output-dir>
systemctl --user stop llama-qwen38.service
pnpm --filter 16-benchmark live-gate baselines/benchmark-v1.live-qwen38.json <new-output-dir>/series.json
```

## What the CLI does unless told otherwise (measured 2026-12-17)

Against a scripted local server, with default options:

- The first request was **36,815 bytes**: a 15,047-character coding-agent
  system prompt and 10 built-in tools, `run_shell_command` and `write_file`
  among them. With `systemPrompt`, all 31 built-ins in `excludeTools` and one
  MCP tool, it was **2,479 bytes**.
- After the result, a **third, hidden model call** ran (memory extraction,
  `write_file` offered). The result message's usage did not count it.
  `memory.enableManagedAutoMemory: false` removes it.
- No `temperature` and no `seed` were sent. `modelProviders[].generationConfig.samplingParams` adds them.
- In-process MCP tools ran **without** calling `canUseTool`. A
  `permissions.ask` rule naming the tool routes it to the callback.
- `maxSessionTurns: 1` let the tool run, then the CLI exited with code 53
  and no result message. The SDK throws; `sdkLoop` maps it to `gave_up`.
- One reply with text and a tool call arrives as **two** assistant messages:
  the text with zero usage, then the tool call with the usage.
- An `strace` of the offline benchmark run saw `connect()` to `127.0.0.1`
  only (plus local D-Bus and nscd sockets), with usage statistics off.

## Live evidence

See `evidence/2026-12-17/` and lesson 0030.

## Lesson 0031: adopt, wrap, or keep (ADR 0006)

ADR 0006 (`docs/adr/0006-keep-the-loop-measure-the-sdk.md`) keeps all seven
jobs in lab 12's loop. This lab stays as the test bench for a future SDK.
Two offline probes run the real CLI against a scripted server
(`tests/probe-server.ts`), with no GPU:

| File | What it measures |
|---|---|
| `tests/park-probe.test.ts` | A held call with no operator: `retry_later`, 1 reply line in the trace, 2 calls at the server. The CLI's session file marks the call `cancelled`. `resume` with approval runs the tool 0 times; `continueLastTurn()` returns `accepted: false`. |
| `tests/deadline-probe.test.ts` | A deadline inside a never-ending call ends the job on time, but the CLI keeps running and the request stays open for the 5 s watched. Stopping the process closes it. |
| `src/cli-processes.ts` | `processesIn(folder)` / `stopProcesses(folder)`: the job's CLI, found by its working folder in `/proc`. Linux only. The SDK exposes no process id. |
| `tests/adr-0006.test.ts` | Phase 5's exit check: lab 12's three live series pass lab 16's live gate; the SDK series is refused. |

The probes stop every CLI they start. If a run is killed part-way, check for
leftovers with `pgrep -f "Qwen Code"`.

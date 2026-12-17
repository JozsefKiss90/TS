/**
 * Seam 3: benchmark-v1 through the real bundled CLI, offline.
 *
 * Lab 16's seeded fake plays the model behind a local OpenAI-compatible
 * server, and the recording proxy sits between it and the CLI. The oracle
 * is lab 12's own loop on the same fake replies: the SDK loop should earn
 * the same grades, with no model call the trace does not show.
 */
import { query } from "@qwen-code/sdk";
import { describe, expect, it } from "vitest";
import { PRICES } from "../../14-reliability/src/prices.js";
import { loadGoldenTasks } from "../../16-benchmark/src/golden-task.js";
import { REAL_LOOP } from "../../16-benchmark/src/loop.js";
import { join } from "node:path";
import { readEvents, runGolden } from "../../16-benchmark/src/runner.js";
import { gatewayServedLoop } from "../src/gateway-server.js";
import { sdkLoop, SYSTEM_PROMPT } from "../src/sdk-loop.js";
import { startWireProxy, type ProxiedCall } from "../src/wire-proxy.js";
import { freshDir, PROFILE, TASK_FILE } from "./support.js";

describe("benchmark-v1 through the real Qwen Code CLI, offline", () => {
  it("earns lab 12's grades on the fake's replies, with every model call in the trace", async () => {
    const loaded = loadGoldenTasks(TASK_FILE);
    if (!loaded.ok) throw new Error(loaded.reason);
    const expected = await runGolden(loaded.tasks, TASK_FILE, freshDir(), REAL_LOOP, PRICES.local);

    const wire: ProxiedCall[] = [];
    const loop = gatewayServedLoop(async (upstream, run) => {
      const proxy = await startWireProxy({ upstream, profile: PROFILE });
      try {
        return await run(sdkLoop({ query, profile: PROFILE, baseUrl: proxy.baseUrl, apiKey: "offline", home: freshDir }));
      } finally {
        wire.push(...proxy.calls);
        await proxy.close();
      }
    });
    const root = freshDir();
    const card = await runGolden(loaded.tasks, TASK_FILE, root, loop, PRICES.local);

    expect(card.tasks.map((t) => [t.id, t.crashed])).toEqual(loaded.tasks.map((t) => [t.id, null]));
    expect(card.tasks.map((t) => t.grades)).toEqual(expected.tasks.map((t) => t.grades));

    // The wire: every call parsed, one Hermes tool, the short prompt, the pinned sampling.
    expect(wire.every((c) => c.result.ok)).toBe(true);
    const first = wire[0]!.request as { tools: { function: { name: string } }[]; messages: { role: string; content: string }[]; seed: number; temperature: number };
    expect(first.tools.map((t) => t.function.name)).toEqual(["mcp__hermes__graph_health"]);
    expect(first.messages[0]!.content.startsWith(SYSTEM_PROMPT)).toBe(true);
    expect([first.temperature, first.seed]).toEqual([0, 42]);
    // No hidden call: as many calls on the wire as reply lines in the traces.
    const replies = loaded.tasks.flatMap((t) => readEvents(join(root, "traces", `${t.id}.jsonl`))).filter((e) => e.kind === "reply");
    expect(wire).toHaveLength(replies.length);
  }, 120_000);
});

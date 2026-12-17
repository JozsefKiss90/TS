/**
 * Lesson 0031, probe 1: can a held SDK job park and resume later?
 *
 * Lab 12 parks a held call: it checkpoints its own state, ends the process,
 * and a second process answers it (lesson 0019). The SDK declares two ways
 * back into a session, `resume` and `continueLastTurn()`. This probe runs
 * the real bundled CLI (0.30.5) on a scripted server and tries both.
 *
 * Measured 2026-12-17: the CLI writes the held call into its own session
 * file as cancelled, then sends one more model call that the Hermes trace
 * never records. A resumed session does not run the held tool: the model is
 * asked again, from a history in which the call was refused.
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { createSdkMcpServer, query, tool, type QueryOptions } from "@qwen-code/sdk";
import { z } from "zod";
import { afterEach, describe, expect, it } from "vitest";
import type { TraceEvent } from "../../07-tool-loop/src/trace.js";
import { stopProcesses } from "../src/cli-processes.js";
import { sdkLoop, type QueryFn } from "../src/sdk-loop.js";
import { SERVER } from "../src/sdk-settings.js";
import { startProbeServer, text, toolCall, type ProbeServer } from "./probe-server.js";
import { freshDir, PROFILE, task } from "./support.js";

const UNUSED_GATEWAY = { complete: () => Promise.reject(new Error("the SDK loop must not use the gateway")) };
const OUTPUT = "graph=atlas nodes=1284 orphans=3 stale_edges=2";

let server: ProbeServer | undefined;
const homes: string[] = [];
afterEach(async () => {
  for (const home of homes.splice(0)) stopProcesses(home);
  await server?.close();
});

/** Parks held-audit through sdkLoop, and keeps what a resume needs. */
async function parkHeldAudit() {
  server = await startProbeServer([toolCall("graph_health", { graph: "atlas" }), text(OUTPUT), text("resumed")]);
  const home = freshDir();
  homes.push(home);
  let used: { prompt: string; options: QueryOptions } | undefined;
  const recordingQuery: QueryFn = (args) => { used = args; return query(args); };
  const loop = sdkLoop({ query: recordingQuery, profile: PROFILE, baseUrl: server.baseUrl, apiKey: "offline", home: () => home });
  const trace: TraceEvent[] = [];
  const result = await loop.run(task("held-audit").spec, UNUSED_GATEWAY, { park: true, trace: { append: (e) => trace.push(e) } });
  // Let the CLI finish what it does after the stop, then end it.
  await new Promise((r) => setTimeout(r, 1_500));
  stopProcesses(home);
  const chats = readdirSync(join(home, ".qwen", "projects"), { recursive: true, encoding: "utf8" })
    .filter((f) => f.endsWith(".jsonl"))
    .map((f) => join(home, ".qwen", "projects", f));
  return { result, trace, used: used!, chats };
}

/** Lab 07's graph_health over a fresh MCP server, counting its runs. */
function countingTools() {
  const runs = { count: 0 };
  const server = createSdkMcpServer({
    name: SERVER,
    tools: [tool("graph_health", "Read a graph's health", { graph: z.string() }, async () => {
      runs.count++;
      return { content: [{ type: "text", text: OUTPUT }] };
    })],
  });
  return { server, runs };
}

describe("parking a held call through the SDK, real CLI, offline", () => {
  it("ends retry_later, and the CLI still sends a model call the trace never sees", async () => {
    const { result, trace } = await parkHeldAudit();
    expect(result.ok && result.report.outcome).toBe("retry_later");
    expect(trace.filter((e) => e.kind === "reply")).toHaveLength(1);
    // The second request carries the refusal back to the model.
    expect(server!.requests).toHaveLength(2);
    expect(JSON.stringify(server!.requests[1]!.messages.at(-1))).toContain("[Operation Cancelled]");
  }, 60_000);

  it("leaves a second record of the job, the CLI's own session file, with the call cancelled", async () => {
    const { chats } = await parkHeldAudit();
    expect(chats).toHaveLength(1);
    const session = readFileSync(chats[0]!, "utf8");
    expect(session).toContain("graph_health");
    expect(session).toContain("[Operation Cancelled]");
  }, 60_000);

  it("a resumed session with the operator's approval does not run the held tool", async () => {
    const { used, chats } = await parkHeldAudit();
    const sessionId = chats[0]!.split("/").at(-1)!.replace(/\.jsonl$/, "");
    const { server: tools, runs } = countingTools();
    let asked = 0;
    const resumed = query({
      prompt: "The operator approved graph_health. Continue the job.",
      options: {
        ...used.options,
        resume: sessionId,
        mcpServers: { [SERVER]: tools },
        canUseTool: async (_name, input) => { asked++; return { behavior: "allow", updatedInput: input }; },
        abortController: new AbortController(),
      },
    });
    const texts: string[] = [];
    for await (const m of resumed) {
      if (m.type === "assistant") texts.push(...m.message.content.flatMap((b) => b.type === "text" ? [b.text] : []));
    }
    expect([runs.count, asked]).toEqual([0, 0]);
    expect(texts).toEqual(["resumed"]);
    // The model saw the refused call in the history, then the new words.
    const last = server!.requests.at(-1)!.messages;
    expect(JSON.stringify(last)).toContain("[Operation Cancelled]");
    expect(JSON.stringify(last.at(-1))).toContain("The operator approved graph_health");
  }, 60_000);

  it("continueLastTurn() refuses, because the CLI already finished the turn", async () => {
    const { used, chats } = await parkHeldAudit();
    const sessionId = chats[0]!.split("/").at(-1)!.replace(/\.jsonl$/, "");
    const controller = new AbortController();
    // An input stream that stays open, so the session waits for control requests.
    let release: () => void = () => {};
    const input = (async function* () { await new Promise<void>((r) => { release = r; }); })();
    const q = query({
      prompt: input as unknown as string,
      options: { ...used.options, resume: sessionId, mcpServers: { [SERVER]: countingTools().server }, abortController: controller },
    });
    const drain = (async () => { try { for await (const _ of q) { /* nothing */ } } catch { /* aborted */ } })();
    const answer = await q.continueLastTurn();
    expect(answer).toMatchObject({ accepted: false });
    release();
    controller.abort();
    await drain;
  }, 60_000);
});

/**
 * Lesson 0031, probe 2: does a deadline stop reach the model server?
 *
 * The real bundled CLI (0.30.5) runs one audit job through `sdkLoop`. The
 * scripted server never finishes its reply, standing in for a long
 * generation. The job's deadline fires in the middle of that call.
 *
 * Lab 17 answers the same question for the hand-written route: its abort
 * closed the stream and llama-server's slot was idle 106 ms later. Measured
 * 2026-12-17 through the SDK: the job ended on time, but the CLI process
 * kept running and kept the request open for the whole 60 s watched.
 * This test watches for 5 s, then stops the CLI itself.
 */
import { query } from "@qwen-code/sdk";
import { afterEach, describe, expect, it } from "vitest";
import { processesIn, stopProcesses } from "../src/cli-processes.js";
import { sdkLoop } from "../src/sdk-loop.js";
import { startProbeServer, type ProbeServer } from "./probe-server.js";
import { freshDir, PROFILE, task } from "./support.js";

const UNUSED_GATEWAY = { complete: () => Promise.reject(new Error("the SDK loop must not use the gateway")) };
const DEADLINE_MS = 4_000;
const WATCH_MS = 5_000;

let server: ProbeServer | undefined;
const homes: string[] = [];
afterEach(async () => {
  for (const home of homes.splice(0)) stopProcesses(home);
  await server?.close();
});

describe("a deadline stop through the SDK, real CLI, offline", () => {
  it("ends the Hermes job on time, but leaves the CLI running and the model request open", async () => {
    server = await startProbeServer([null]);
    const home = (): string => { const dir = freshDir(); homes.push(dir); return dir; };
    const loop = sdkLoop({ query, profile: PROFILE, baseUrl: server.baseUrl, apiKey: "offline", home });
    const spec = { ...task("audit").spec, deadlineMs: DEADLINE_MS };

    const started = Date.now();
    const result = await loop.run(spec, UNUSED_GATEWAY, { park: false });
    const ended = Date.now() - started;

    // Hermes's side: the job ends at its deadline, with no reply counted.
    expect(result.ok && result.report.outcome).toBe("out_of_time");
    expect(ended).toBeGreaterThanOrEqual(DEADLINE_MS);
    expect(ended).toBeLessThan(DEADLINE_MS + 2_000);
    expect(server.requests).toHaveLength(1);

    // The model server's side: nothing told it to stop.
    await new Promise((r) => setTimeout(r, WATCH_MS));
    expect(server.dropped).toEqual([]);
    expect(processesIn(homes[0]!).length).toBeGreaterThan(0);

    // Stopping the CLI process is what ends the request.
    stopProcesses(homes[0]!);
    await new Promise((r) => setTimeout(r, 500));
    expect(server.dropped).toHaveLength(1);
  }, 30_000);
});

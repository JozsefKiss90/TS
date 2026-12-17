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
 * kept running and kept the request open for the whole 60 s watched by
 * hand. This test watches for 5 s, then stops the CLI itself.
 */
import { readFileSync } from "node:fs";
import { query } from "@qwen-code/sdk";
import { afterEach, describe, expect, it } from "vitest";
import { processesIn, stopProcesses } from "../src/cli-processes.js";
import { sdkLoop } from "../src/sdk-loop.js";
import { jobFolders, sleep, startProbeServer, UNUSED_GATEWAY, type ProbeServer } from "./probe-server.js";
import { PROFILE, task } from "./support.js";

const DEADLINE_MS = 4_000;
/** How long after the job ends the test watches the model server. */
const WATCH_MS = 5_000;
/** Time for a killed process's socket to close. */
const CLOSE_MS = 500;

/** The parent process id, field 4 of /proc/<pid>/stat (the name in field 2 has no spaces here). */
const parentOf = (pid: number): number => Number(readFileSync(`/proc/${pid}/stat`, "utf8").split(" ")[3]);

let server: ProbeServer | undefined;
const folders = jobFolders();
afterEach(async () => {
  folders.stopAll();
  await server?.close();
});

describe("a deadline stop through the SDK, real CLI, offline", () => {
  it("ends the Hermes job on time, but leaves the CLI running and the model request open", async () => {
    server = await startProbeServer([null]);
    let jobHome = "";
    const loop = sdkLoop({ query, profile: PROFILE, baseUrl: server.baseUrl, apiKey: "offline", home: () => (jobHome = folders.make()) });
    const spec = { ...task("audit").spec, deadlineMs: DEADLINE_MS };

    const started = Date.now();
    const result = await loop.run(spec, UNUSED_GATEWAY, { park: false });
    const ended = Date.now() - started;

    // Hermes's side: the job ends at its deadline (measured 4,016 to 4,023 ms).
    expect(result.ok && result.report.outcome).toBe("out_of_time");
    expect(ended).toBeGreaterThanOrEqual(DEADLINE_MS);
    expect(ended).toBeLessThan(DEADLINE_MS + 500);
    expect(server.requests).toHaveLength(1);

    // The model server's side: nothing told it to stop, and it kept sending.
    const framesAtStop = server.slowFrames();
    await sleep(WATCH_MS);
    expect(server.dropped).toEqual([]);
    expect(server.slowFrames()).toBeGreaterThan(framesAtStop + 10);

    // The CLI still runs in the job's folder, and the Hermes process is not its parent.
    const running = processesIn(jobHome);
    expect(running.length).toBeGreaterThan(0);
    expect(running.map(parentOf)).not.toContain(process.pid);

    // Stopping the CLI process is what ends the request.
    stopProcesses(jobHome);
    await sleep(CLOSE_MS);
    expect(server.dropped).toHaveLength(1);
  }, 30_000);
});

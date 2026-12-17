/**
 * The process finder lesson 0031's probes use (Linux only: it reads /proc).
 *
 * Each SDK job runs the CLI in its own fresh folder, so "a process whose
 * working folder is inside the job's folder" names that job's CLI and
 * nothing else on the machine.
 */
import { spawn } from "node:child_process";
import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { processesIn, stopProcesses } from "../src/cli-processes.js";
import { sleep } from "./probe-server.js";
import { freshDir } from "./support.js";

/** Time for a spawned process to have its working folder in /proc. */
const SPAWN_MS = 50;
/** Time for a killed process to leave /proc. */
const EXIT_MS = 100;

const started: number[] = [];
afterEach(() => { for (const pid of started.splice(0)) try { process.kill(pid, "SIGKILL"); } catch { /* gone */ } });

function sleeper(cwd: string): number {
  const child = spawn("sleep", ["30"], { cwd, stdio: "ignore" });
  started.push(child.pid!);
  return child.pid!;
}

describe("processesIn", () => {
  it("finds a process running in the folder or below it, and none elsewhere", async () => {
    const job = freshDir();
    const work = join(job, "work");
    mkdirSync(work);
    const inside = sleeper(work);
    const outside = sleeper(freshDir());
    await sleep(SPAWN_MS);
    const found = processesIn(job);
    expect(found).toContain(inside);
    expect(found).not.toContain(outside);
  });

  it("does not match a folder that only shares a name prefix", async () => {
    const job = freshDir();
    mkdirSync(`${job}-other`);
    sleeper(`${job}-other`);
    await sleep(SPAWN_MS);
    expect(processesIn(job)).toEqual([]);
  });

  it("stopProcesses kills what it finds, and the folder is then empty of processes", async () => {
    const job = freshDir();
    sleeper(job);
    await sleep(SPAWN_MS);
    expect(stopProcesses(job)).toHaveLength(1);
    await sleep(EXIT_MS);
    expect(processesIn(job)).toEqual([]);
  });
});

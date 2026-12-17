/**
 * Which processes still run inside a job's folder (lesson 0031). Linux only.
 *
 * Lab 18 gives every SDK job a fresh folder, and the Qwen Code CLI runs with
 * its working folder inside it. So a process whose working folder is inside
 * the job's folder is that job's CLI, or something the CLI started.
 *
 * Lesson 0031 measured why this is needed: after a deadline abort in the
 * middle of a model call, CLI 0.30.5 was no longer a child of the Hermes
 * process, yet it still ran and still held the model request open more than
 * 60 s later. The SDK exposes no process id, so the folder is the handle.
 */
import { readdirSync, readlinkSync } from "node:fs";
import { resolve, sep } from "node:path";

/** Process ids whose working folder is `folder` or below it. */
export function processesIn(folder: string): number[] {
  const root = resolve(folder);
  const found: number[] = [];
  for (const entry of readdirSync("/proc")) {
    if (!/^\d+$/.test(entry)) continue;
    let cwd: string;
    try {
      cwd = readlinkSync(`/proc/${entry}/cwd`);
    } catch {
      continue; // gone, or not ours to read
    }
    if (cwd === root || cwd.startsWith(root + sep)) found.push(Number(entry));
  }
  return found;
}

/** Sends SIGKILL to every process in `folder`, and returns the ids it signalled. */
export function stopProcesses(folder: string): number[] {
  const pids = processesIn(folder);
  for (const pid of pids) {
    try {
      process.kill(pid, "SIGKILL");
    } catch {
      // already gone
    }
  }
  return pids;
}

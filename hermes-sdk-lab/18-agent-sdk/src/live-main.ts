/**
 * `pnpm live --local-only <profile.json> <new-output-dir>` (lesson 0030).
 *
 * One live benchmark-v1 series through the Qwen Code SDK. Same preflight,
 * same key file, same server as lesson 0029. Nothing runs at import.
 */
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { query } from "@qwen-code/sdk";
import { ModelProfileSchema } from "../../07-tool-loop/src/model-profile.js";
import { sysfsGpuMeter } from "../../17-local-gateway/src/gpu-meter.js";
import { verifyLocalServer } from "../../17-local-gateway/src/verify-server.js";
import { runSdkSeries } from "./live-trials.js";

const [confirm, profilePath, output] = process.argv.slice(2);
if (confirm !== "--local-only" || !profilePath || !output || !process.env["LLAMA_API_KEY_FILE"]) {
  throw new Error("usage: LLAMA_API_KEY_FILE=<path> pnpm live --local-only <pinned-profile.json> <new-output-dir>");
}
const profile = ModelProfileSchema.parse(JSON.parse(readFileSync(profilePath, "utf8")));
const apiKey = readFileSync(process.env["LLAMA_API_KEY_FILE"], "utf8").trim();
if (!apiKey || apiKey.includes("\n")) throw new Error("expected one nonempty API key");
const homes = mkdtempSync(join(tmpdir(), "lab18-homes-"));
const SERVER = "http://127.0.0.1:8081";
let job = 0;
const result = await runSdkSeries({
  taskFile: fileURLToPath(new URL("../../16-benchmark/tasks/benchmark-v1.json", import.meta.url)),
  root: resolve(output), profile, query, apiKey,
  upstream: SERVER,
  home: () => mkdtempSync(join(homes, `job-${++job}-`)),
  preflight: () => verifyLocalServer(`${SERVER}/v1`, apiKey, profile),
  ...(process.env["GPU_BUSY_FILE"] ? { gpu: sysfsGpuMeter(process.env["GPU_BUSY_FILE"]) } : {}),
});
console.log("model measurement", result.profileHash, "loop", result.loop);
for (const t of result.card.tasks) console.log(`${t.id}: ${t.passed}/${t.runs.length}, pass^4=${t.passHatK}`);
console.log(`protocol ${result.series.protocol.valid}/${result.series.protocol.total}`);

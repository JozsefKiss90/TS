import { mkdirSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { ModelProfileSchema } from "../../07-tool-loop/src/model-profile.js";
import { writeAtomic } from "../../14-reliability/src/landing.js";
import { REAL_LOOP } from "../../16-benchmark/src/loop.js";
import { runLiveTrials } from "./live-trials.js";
import { OpenAICompatGateway } from "./openai-compat-gateway.js";
import { recordingFetch } from "./wire-recorder.js";
import { sysfsGpuMeter } from "./gpu-meter.js";
import { verifyLocalServer } from "./verify-server.js";

const [confirm, profilePath, output] = process.argv.slice(2);
if (confirm !== "--local-only" || !profilePath || !output || !process.env["LLAMA_API_KEY_FILE"]) {
  throw new Error("usage: LLAMA_API_KEY_FILE=<path> pnpm live --local-only <pinned-profile.json> <new-output-dir>");
}
const profile = ModelProfileSchema.parse(JSON.parse(readFileSync(profilePath, "utf8")));
const apiKey = readFileSync(process.env["LLAMA_API_KEY_FILE"], "utf8").trim();
if (!apiKey || apiKey.includes("\n")) throw new Error("expected one nonempty API key");
const taskFile = fileURLToPath(new URL("../../16-benchmark/tasks/benchmark-v1.json", import.meta.url));
let exchange = 0;
const http = recordingFetch((wire) => {
  const directory = resolve(output, "wire");
  mkdirSync(directory, { recursive: true });
  writeAtomic(resolve(directory, `exchange-${++exchange}.json`), `${JSON.stringify(wire, null, 2)}\n`);
});
const result = await runLiveTrials({
  taskFile, root: resolve(output), loop: REAL_LOOP, profile,
  gateway: (p) => new OpenAICompatGateway({ profile: p, apiKey, baseUrl: "http://127.0.0.1:8081/v1" }, http),
  preflight: () => verifyLocalServer("http://127.0.0.1:8081/v1", apiKey, profile),
  ...(process.env["GPU_BUSY_FILE"] ? { gpu: sysfsGpuMeter(process.env["GPU_BUSY_FILE"]) } : {}),
});
console.log("model measurement", result.profileHash);
for (const t of result.card.tasks) console.log(`${t.id}: ${t.passed}/20, pass^4=${t.passHatK}`);

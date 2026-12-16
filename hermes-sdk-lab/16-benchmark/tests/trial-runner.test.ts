import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, it } from "vitest";
import { PRICES } from "../../14-reliability/src/prices.js";
import { GoldenFileSchema } from "../src/golden-task.js";
import { REAL_LOOP } from "../src/loop.js";
import { runTrials } from "../src/trials.js";

it("routes injected trials through runTrials without reading fake fixtures", async () => {
  const root = mkdtempSync(join(tmpdir(), "qwen-trial-runner-"));
  const { tasks } = GoldenFileSchema.parse({ tasks: [{
    id: "synthetic", fixture: "does-not-exist.jsonl",
    spec: { title: "test", owner: "test", instruction: "test", costCeilingTokens: 100, maxTokens: 64,
      allowedTools: [], outputPath: "test.md" },
    expect: { status: "done", outcome: "landed" }, graders: ["ends_as_expected"],
  }] });
  try {
    const seeds: number[] = [];
    const card = await runTrials(tasks, "does-not-exist.json", root, REAL_LOOP, PRICES.local, {
      n: 20, k: 4, trialRunner: async (task, seed, directory) => {
        expect(task.id).toBe("synthetic");
        expect(directory).toBe(root);
        seeds.push(seed);
        return { seed, variant: `recording-${seed}`, pass: true, failed: [] };
      },
    });
    expect(seeds).toEqual(Array.from({ length: 20 }, (_, i) => i + 1));
    expect(card.tasks[0]).toMatchObject({ passed: 20, passRate: 1, passHatK: 1 });
    expect(JSON.parse(readFileSync(join(root, "trials.json"), "utf8"))).toEqual(card);
  } finally { rmSync(root, { recursive: true, force: true }); }
});

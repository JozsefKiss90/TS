import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { expect, it } from "vitest";

const cli = fileURLToPath(new URL("../src/live-gate-main.ts", import.meta.url));

it("runs the live gate CLI and refuses fake baselines and repeated promotion files", () => {
  const root = mkdtempSync(join(tmpdir(), "qwen-live-cli-"));
  const hash = `sha256:${"a".repeat(64)}`, profileHash = `sha256:${"b".repeat(64)}`;
  const baseline = {
    measurement: "model measurement", benchmark: "benchmark-v1", hash, profileHash,
    adr: "docs/adr/0005-promotion-rule-for-a-live-baseline.md",
    n: 20, k: 4, newFailureFrequency: 0.05, protocolMinimum: 0.95,
    tasks: [{ id: "test", interval: [0.5, 1], failures: [] }],
  };
  const series = {
    measurement: "model measurement", hash, profileHash, protocol: { valid: 20, total: 20 },
    card: { loop: "test", n: 20, k: 4, tasks: [{
      id: "test", passed: 20, passRate: 1, passHatK: 1,
      runs: Array.from({ length: 20 }, (_, i) => ({ seed: i + 1, variant: `recording-${i}`, pass: true, failed: [] })),
    }] },
  };
  const invoke = (...args: string[]) => execFileSync(process.execPath, ["--import", "tsx", cli, ...args],
    { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  try {
    const baselineFile = join(root, "baseline.json"), seriesFile = join(root, "series.json");
    writeFileSync(baselineFile, JSON.stringify(baseline));
    writeFileSync(seriesFile, JSON.stringify(series));
    expect(invoke(baselineFile, seriesFile)).toContain("PASSED live gate");
    writeFileSync(baselineFile, JSON.stringify({ benchmark: "benchmark-v1", hash, loop: "fake", tasks: [] }));
    expect(() => invoke(baselineFile, seriesFile)).toThrow();
    expect(() => invoke("--promote", "--adr", baseline.adr, "--new-failure-frequency", "0.05",
      "--output", baselineFile, seriesFile, seriesFile, seriesFile)).toThrow();
  } finally { rmSync(root, { recursive: true, force: true }); }
});

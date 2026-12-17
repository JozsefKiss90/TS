import { describe, expect, it } from "vitest";
import { TaskSpecSchema } from "../../07-tool-loop/src/task-spec.js";
import { sdkSettings } from "../src/sdk-settings.js";
import { PROFILE } from "./support.js";

const spec = TaskSpecSchema.parse({
  title: "Audit the atlas graph", owner: "themis",
  instruction: "Summarize the atlas graph health check in three bullet points.",
  costCeilingTokens: 2000, maxTokens: 512,
  allowedTools: ["graph_health"], approvalRequired: ["graph_health"],
  outputPath: "vault/audits/atlas.md",
});

describe("sdkSettings", () => {
  it("turns off what the CLI would do unasked, pins sampling, and holds the spec's held tools", () => {
    expect(sdkSettings(spec, PROFILE, "http://127.0.0.1:9999/v1")).toEqual({
      privacy: { usageStatisticsEnabled: false },
      memory: { enableManagedAutoMemory: false, enableManagedAutoDream: false },
      modelProviders: {
        openai: [{
          id: "local-qwen38", name: "local-qwen38", envKey: "OPENAI_API_KEY",
          baseUrl: "http://127.0.0.1:9999/v1",
          generationConfig: {
            samplingParams: { temperature: 0, top_p: 1, top_k: 0, min_p: 0, seed: 42, max_tokens: 512 },
          },
        }],
      },
      permissions: { ask: ["mcp__hermes__graph_health"] },
    });
  });

  it("asks for nothing when the spec holds nothing", () => {
    const open = TaskSpecSchema.parse({ ...spec, approvalRequired: [] });
    expect(sdkSettings(open, PROFILE, "http://127.0.0.1:9999/v1").permissions).toEqual({ ask: [] });
  });
});

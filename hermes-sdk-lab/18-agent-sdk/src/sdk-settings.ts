/**
 * The Qwen Code settings for one job (lesson 0030).
 *
 * `query()` starts the Qwen Code CLI, and the CLI reads settings.json from
 * its home folder. Each job gets a fresh home, so these settings are the
 * job's settings and nothing on the workstation leaks in.
 *
 * Every line below answers something the CLI does unless told otherwise.
 * Measured against a scripted server on 2026-12-17 with SDK 0.1.56 / CLI 0.30.5,
 * except `privacy`, which comes from the Qwen Code privacy docs:
 *
 *   privacy        — usage statistics go to an Alibaba Cloud endpoint unless
 *                    turned off. ADR 0004 allows local traffic only.
 *   memory         — after the result, the CLI made a third, hidden model call
 *                    (memory extraction, with write_file offered). The result's
 *                    usage did not count it.
 *   modelProviders — the CLI sent no temperature and no seed. The profile pins
 *                    both on every request, as lab 17 does.
 *   permissions    — in-process MCP tools ran without asking. An `ask` rule is
 *                    what routes a held tool to the canUseTool callback.
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import type { ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import type { TaskSpec } from "../../07-tool-loop/src/task-spec.js";

/** The name lab 18 gives its in-process MCP server. */
export const SERVER = "hermes";

/** The name the CLI gives an MCP tool: `mcp__<server>__<tool>`. */
export const mcpName = (tool: string): string => `mcp__${SERVER}__${tool}`;

/** The tool name the spec uses, or null for a name that is not one of ours. */
export function bareName(name: string): string | null {
  const prefix = `mcp__${SERVER}__`;
  return name.startsWith(prefix) ? name.slice(prefix.length) : null;
}

export function sdkSettings(spec: TaskSpec, profile: ModelProfile, baseUrl: string) {
  return {
    privacy: { usageStatisticsEnabled: false },
    memory: { enableManagedAutoMemory: false, enableManagedAutoDream: false },
    modelProviders: {
      openai: [{
        id: profile.id, name: profile.id, envKey: "OPENAI_API_KEY", baseUrl,
        generationConfig: {
          samplingParams: {
            temperature: profile.sampling.temperature, top_p: profile.sampling.topP,
            top_k: profile.sampling.topK, min_p: profile.sampling.minP, seed: profile.seed,
            max_tokens: spec.maxTokens,
          },
        },
      }],
    },
    permissions: { ask: spec.approvalRequired.map(mcpName) },
  };
}

/** Writes `<home>/.qwen/settings.json` and returns the `.qwen` folder. */
export function writeSdkHome(home: string, settings: ReturnType<typeof sdkSettings>): string {
  const dir = join(home, ".qwen");
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "settings.json"), `${JSON.stringify(settings, null, 2)}\n`);
  return dir;
}

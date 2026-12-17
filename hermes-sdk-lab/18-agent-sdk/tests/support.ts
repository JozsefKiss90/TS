import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { QueryOptions, SDKMessage } from "@qwen-code/sdk";
import { ModelProfileSchema } from "../../07-tool-loop/src/model-profile.js";
import { runTool } from "../../07-tool-loop/src/tools.js";
import { loadGoldenTasks, type GoldenTask } from "../../16-benchmark/src/golden-task.js";
import type { QueryFn } from "../src/sdk-loop.js";
import { bareName, mcpName } from "../src/sdk-settings.js";

/** The pinned profile lessons 0028 and 0029 measured with. */
export const PROFILE = ModelProfileSchema.parse(JSON.parse(readFileSync(
  new URL("../../17-local-gateway/profiles/local-qwen38.json", import.meta.url), "utf8")));

export const TASK_FILE = new URL("../../16-benchmark/tasks/benchmark-v1.json", import.meta.url).pathname;

export function task(id: string): GoldenTask {
  const loaded = loadGoldenTasks(TASK_FILE);
  if (!loaded.ok) throw new Error(loaded.reason);
  const found = loaded.tasks.find((t) => t.id === id);
  if (found === undefined) throw new Error(`no task ${id}`);
  return found;
}

export const freshDir = (): string => mkdtempSync(join(tmpdir(), "lab18-"));

/** One model turn the scripted CLI plays. Tool names are the spec's names. */
export interface ScriptedTurn {
  text?: string;
  tools?: { name: string; input: unknown }[];
  usage: { input: number; output: number };
}

/**
 * A test double for `query()`. It plays the CLI's side from a script:
 * the init message, one assistant message per model call, and the tool
 * results. It asks `canUseTool` for the names the settings hold, runs
 * lab 07's tools, ends at `maxSessionTurns` the way CLI 0.30.5 does (an
 * exit, no result message), and honours the abort controller.
 *
 * The real CLI is exercised by the offline benchmark test instead.
 */
export function scriptedQuery(turns: ScriptedTurn[], o: { held?: string[]; offered?: string[]; hang?: boolean; split?: boolean } = {}) {
  const seen: { prompt: string; options: QueryOptions }[] = [];
  const query: QueryFn = ({ prompt, options }) => {
    seen.push({ prompt, options });
    return (async function* (): AsyncGenerator<SDKMessage> {
      const session = "s-1";
      const tools = o.offered ?? ["graph_health"].map(mcpName);
      yield { type: "system", subtype: "init", uuid: "u0", session_id: session, tools };
      if (o.hang) {
        // A model that never answers: wait until the session is aborted.
        await new Promise((_, reject) => options.abortController?.signal.addEventListener("abort", () => reject(new Error("aborted"))));
      }
      let turn = 0;
      for (const step of turns) {
        if (options.maxSessionTurns !== undefined && turn >= options.maxSessionTurns) {
          throw new Error("CLI process exited with code 53");
        }
        options.abortController?.signal.throwIfAborted();
        turn++;
        const calls = (step.tools ?? []).map((t, i) => ({ type: "tool_use" as const, id: `call_${turn}_${i}`, name: mcpName(t.name), input: t.input }));
        if (o.split && step.text && calls.length) {
          // CLI 0.30.5 sends a reply's text as its own assistant message, with zero usage,
          // before the message that carries the tool calls and the usage.
          yield {
            type: "assistant", uuid: `a${turn}t`, session_id: session, parent_tool_use_id: null,
            message: { id: `m${turn}t`, type: "message", role: "assistant", model: "local-qwen38", content: [{ type: "text", text: step.text }], stop_reason: null, usage: { input_tokens: 0, output_tokens: 0 } },
          };
          yield {
            type: "assistant", uuid: `a${turn}`, session_id: session, parent_tool_use_id: null,
            message: { id: `m${turn}`, type: "message", role: "assistant", model: "local-qwen38", content: calls, stop_reason: "tool_use", usage: { input_tokens: step.usage.input, output_tokens: step.usage.output } },
          };
        } else yield {
          type: "assistant", uuid: `a${turn}`, session_id: session, parent_tool_use_id: null,
          message: {
            id: `m${turn}`, type: "message", role: "assistant", model: "local-qwen38",
            content: [...(step.text ? [{ type: "text" as const, text: step.text }] : []), ...calls],
            stop_reason: calls.length ? "tool_use" : null,
            usage: { input_tokens: step.usage.input, output_tokens: step.usage.output },
          },
        };
        options.abortController?.signal.throwIfAborted();
        for (const call of calls) {
          const name = bareName(call.name) ?? call.name;
          let content: string, failed: boolean;
          if ((o.held ?? []).includes(name)) {
            const answer = await options.canUseTool!(call.name, call.input as Record<string, unknown>, { signal: new AbortController().signal });
            if (answer.behavior === "deny") {
              yield { type: "user", session_id: session, parent_tool_use_id: null, message: { role: "user", content: [{ type: "tool_result", tool_use_id: call.id, is_error: true, content: `[Operation Cancelled] Reason: ${answer.message}` }] } };
              if (answer.interrupt) throw new Error("interrupted");
              continue;
            }
          }
          ({ output: content, failed } = runTool({ id: call.id, name, input: call.input }, ["graph_health"]));
          yield { type: "user", session_id: session, parent_tool_use_id: null, message: { role: "user", content: [{ type: "tool_result", tool_use_id: call.id, is_error: failed, content }] } };
        }
      }
      yield {
        type: "result", subtype: "success", uuid: "r", session_id: session, is_error: false,
        duration_ms: 1, duration_api_ms: 1, num_turns: turn, result: turns.at(-1)?.text ?? "",
        usage: { input_tokens: 0, output_tokens: 0 }, permission_denials: [],
      };
    })();
  };
  return { query, seen };
}

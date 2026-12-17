/**
 * The Qwen Code SDK as a loop under test (lesson 0030).
 *
 * `sdkLoop` returns lab 16's NamedLoop, so the benchmark runner, lab 14's
 * landing and lab 16's graders run it unchanged. Inside, `query()` starts
 * the Qwen Code CLI as a child process. The CLI owns the loop and calls the
 * model itself, so the `gateway` argument is never used: lab 07's port is
 * bypassed. What stays Hermes code:
 *
 *   - the tools (lab 07's catalogue, served over an in-process MCP server)
 *   - the permission decision (lab 07's gateToolCall, from canUseTool)
 *   - the token ceiling and the deadline (this wrapper aborts the query)
 *   - the trace (this wrapper writes lab 07's lines from the SDK's messages)
 */
import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { createSdkMcpServer, tool, type QueryOptions, type SDKMessage } from "@qwen-code/sdk";
import { z } from "zod";
import { gateToolCall } from "../../07-tool-loop/src/approval.js";
import type { ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import type { JobReport } from "../../07-tool-loop/src/supervisor.js";
import { offerTools, runTool } from "../../07-tool-loop/src/tools.js";
import type { TraceEvent } from "../../07-tool-loop/src/trace.js";
import type { NamedLoop } from "../../16-benchmark/src/loop.js";
import { bareName, mcpName, SERVER, sdkSettings, writeSdkHome } from "./sdk-settings.js";

/** The shape of `query()` that this loop uses, so a test can stand in for the CLI. */
export type QueryFn = (args: { prompt: string; options: QueryOptions }) => AsyncIterable<SDKMessage>;

export interface SdkLoopDeps {
  query: QueryFn;
  profile: ModelProfile;
  /** Where the CLI sends model calls: llama-server, or the recording proxy in front of it. */
  baseUrl: string;
  apiKey: string;
  /** A fresh, empty folder per job: the CLI's home and working folder live in it. */
  home: () => string;
}

/**
 * Every built-in tool CLI 0.30.5 offers, read from its init message on
 * 2026-12-17. Excluded, because a Hermes job may call only its spec's tools.
 * A newer CLI may add names, so the init check below fails closed.
 */
export const BUILTIN_TOOLS = [
  "web_fetch", "get_goal", "update_goal", "tool_call", "tool_search", "skill", "grep_search", "edit",
  "notebook_edit", "write_file", "run_shell_command", "report_findings", "ask_user_question",
  "enter_worktree", "exit_worktree", "cron_create", "cron_list", "cron_delete", "loop_wakeup", "monitor",
  "read_mcp_resource", "prune_tool_result", "agent", "list_agents", "task_stop", "send_message",
  "read_file", "manage_memory", "search_memory", "zoom_image", "glob",
];

/** The loop name in traces, series metadata and lab 16's runner. */
export const LOOP_NAME = "qwen-sdk";

/** A short prompt in place of Qwen Code's 15 KB coding-agent prompt. */
export const SYSTEM_PROMPT = "You are a Hermes worker. Complete the task with the tools you are given.";

type Outcome = JobReport["outcome"];

export function sdkLoop(deps: SdkLoopDeps): NamedLoop {
  return {
    name: LOOP_NAME,
    run: async (spec, _gateway, options) => {
      const append = (event: TraceEvent): void => options.trace?.append(event);
      const now = (): number => Date.now();
      append({ kind: "job_started", at: now(), title: spec.title, owner: spec.owner, instruction: spec.instruction, costCeilingTokens: spec.costCeilingTokens });

      // The evidence gate (lesson 0016), before anything starts: no pack, no dispatch.
      const asked = spec.evidenceQueries;
      const pack = options.pack;
      if (asked.length > 0 && (pack === undefined || !asked.every((q) => pack.queries.includes(q)))) {
        const note = pack === undefined
          ? `spec asks for evidence on ${asked.join(", ")} and no admitted pack arrived`
          : `the pack answers [${pack.queries.join(", ")}] and the spec asks for [${asked.join(", ")}]`;
        append({ kind: "job_ended", at: now(), outcome: "no_evidence", modelCalls: 0, tokensSpent: 0, notes: [note] });
        return { ok: true, report: { task: spec.title, outcome: "no_evidence", modelCalls: 0, toolRuns: [], tokensSpent: 0, evidenceIds: [], notes: [note] } };
      }
      if (pack !== undefined) {
        append({ kind: "evidence_used", at: now(), queries: pack.queries, snapshot: pack.snapshot, assembledAt: pack.assembledAt, ids: pack.ids, chars: pack.text.length });
      }

      const home = deps.home();
      const work = join(home, "work");
      mkdirSync(work, { recursive: true });
      const qwenHome = writeSdkHome(home, sdkSettings(spec, deps.profile, deps.baseUrl));

      const server = createSdkMcpServer({
        name: SERVER,
        tools: offerTools(spec.allowedTools).map((offered) => tool(
          offered.name, offered.description,
          // Lab 07 declares each schema once in zod and offers it as JSON
          // Schema. Rebuilding zod from that JSON keeps one source of truth.
          // The tool body still parses with lab 07's own schema in runTool.
          (z.fromJSONSchema(offered.inputSchema as Parameters<typeof z.fromJSONSchema>[0]) as z.ZodObject).shape,
          async (args) => {
            const outcome = runTool({ id: offered.name, name: offered.name, input: args }, spec.allowedTools);
            return { content: [{ type: "text", text: outcome.output }], isError: outcome.failed };
          },
        )),
      });

      const controller = new AbortController();
      let calls = 0, tokens = 0;
      const toolRuns: string[] = [];
      const names = new Map<string, string>();
      let outcome: Outcome = "gave_up";
      /** Set when this wrapper stops the session itself, with the outcome it means. */
      let stopped: Outcome | null = null;
      const notes: string[] = [];
      const stop = (why: Outcome, note: string): void => {
        if (stopped !== null) return;
        stopped = why;
        notes.push(note);
        controller.abort();
      };

      /** The messages of the model call in progress. */
      const pending = { text: "", calls: [] as { id: string; name: string; input: unknown }[] };
      const flush = (inputTokens: number, outputTokens: number, requestId: string | null): void => {
        calls++;
        for (const c of pending.calls) {
          names.set(c.id, c.name);
          append({ kind: "gate", at: now(), call: calls, tool: c.name, decision: gateToolCall(c.name, spec) });
        }
        // The SDK reports a call only when it is over, so call_started and
        // reply share one time. Lab 07's trace times the call; this one cannot.
        append({ kind: "call_started", at: now(), call: calls });
        append({
          kind: "reply", at: now(), call: calls, stop: pending.calls.length ? "wants_tool" : "completed",
          text: pending.text, calls: pending.calls, inputTokens, outputTokens, requestId,
        });
        pending.text = "";
        pending.calls = [];
        tokens += inputTokens + outputTokens;
        // The SDK has no token ceiling. Lab 07 checks before a call; this
        // wrapper sees usage only after one, so it stops the next call.
        if (tokens > spec.costCeilingTokens) stop("over_budget", `${tokens} tokens, over the ceiling of ${spec.costCeilingTokens}`);
      };

      /**
       * The CLI calls this only for names a settings `ask` rule holds. The
       * decision is lab 07's gate; the SDK only carries the question.
       */
      const canUseTool: QueryOptions["canUseTool"] = async (name, input) => {
        const bare = bareName(name);
        const decision = bare === null ? "not_permitted" : gateToolCall(bare, spec);
        if (bare === null || decision === "not_permitted") {
          return { behavior: "deny", message: `Tool "${name}" is not permitted by this job's allowedTools.` };
        }
        if (decision === "auto") return { behavior: "allow", updatedInput: input };
        if (options.approver === undefined) {
          append({ kind: "approval", at: now(), tool: bare, verdict: "no_channel" });
          if (options.park) {
            // Lab 12 parks here and checkpoints its state. The CLI's session
            // is not Hermes state, so this loop cannot park: it stops instead,
            // and the job is retried. It never approves on its own.
            stop("retry_later", `${bare} is held and no operator is wired; the SDK session cannot be parked`);
            return { behavior: "deny", message: "held for an operator", interrupt: true };
          }
          return { behavior: "deny", message: "held for an operator, and none is wired" };
        }
        const verdict = await options.approver.decide({ id: bare, name: bare, input });
        append({ kind: "approval", at: now(), tool: bare, verdict });
        return verdict === "approved" ? { behavior: "allow", updatedInput: input } : { behavior: "deny", message: "the operator denied this call" };
      };

      const messages = deps.query({
        // The pack goes in front of the operator's words, as in lab 12.
        prompt: pack === undefined ? spec.instruction : `${pack.text}\n\n${spec.instruction}`,
        options: {
          cwd: work, model: deps.profile.id, authType: "openai",
          env: { HOME: home, QWEN_HOME: qwenHome, OPENAI_BASE_URL: deps.baseUrl, OPENAI_API_KEY: deps.apiKey, QWEN_USAGE_STATISTICS_ENABLED: "false" },
          systemPrompt: SYSTEM_PROMPT,
          excludeTools: BUILTIN_TOOLS,
          permissionMode: "default",
          mcpServers: { [SERVER]: server },
          canUseTool,
          maxSessionTurns: spec.maxModelCalls,
          abortController: controller,
        },
      });

      // The SDK has no job deadline either. Both ways a job runs out of
      // time end the session from outside.
      const deadline = setTimeout(() => stop("out_of_time", `past the deadline of ${spec.deadlineMs} ms`), spec.deadlineMs);
      const onAbort = (): void => stop("out_of_time", "the operator aborted the job");
      options.signal?.addEventListener("abort", onAbort, { once: true });
      if (options.signal?.aborted) onAbort();
      try {
        for await (const message of messages) {
          if (message.type === "system" && message.subtype === "init") {
            const ours = new Set(offerTools(spec.allowedTools).map((t) => mcpName(t.name)));
            const extra = (message.tools ?? []).filter((t) => !ours.has(t));
            if (extra.length > 0) {
              controller.abort();
              throw new Error(`the CLI offered tools outside the spec: ${extra.join(", ")}`);
            }
          } else if (message.type === "assistant" && message.parent_tool_use_id === null) {
            // CLI 0.30.5 sends a reply's text as its own message with zero
            // usage, then the tool calls with the call's usage. One model call
            // is every message up to the one that carries usage.
            const { content, usage } = message.message;
            pending.text += content.flatMap((b) => b.type === "text" ? [b.text] : []).join("");
            pending.calls.push(...content.flatMap((b) => b.type === "tool_use" ? [{ id: b.id, name: bareName(b.name) ?? b.name, input: b.input }] : []));
            if (usage.input_tokens + usage.output_tokens > 0) flush(usage.input_tokens, usage.output_tokens, message.message.id);
          } else if (message.type === "user" && Array.isArray(message.message.content)) {
            for (const block of message.message.content) {
              if (block.type !== "tool_result") continue;
              const name = names.get(block.tool_use_id) ?? "unknown";
              const output = typeof block.content === "string" ? block.content : JSON.stringify(block.content ?? "");
              append({ kind: "tool_result", at: now(), id: block.tool_use_id, tool: name, failed: block.is_error === true, output });
              if (block.is_error !== true) toolRuns.push(name);
            }
          } else if (message.type === "result") {
            if (pending.text || pending.calls.length) {
              notes.push("the CLI sent a reply with no usage; it is recorded at zero tokens");
              flush(0, 0, null);
            }
            outcome = message.is_error ? "gave_up" : "landed";
          }
        }
      } catch (error) {
        if (stopped === null) {
          // CLI 0.30.5 ends a session at maxSessionTurns by exiting with code
          // 53 and no result message. That is the call cap, Hermes's gave_up.
          const capped = error instanceof Error && error.message.includes("exited with code 53") && calls >= spec.maxModelCalls;
          if (!capped) throw error;
          notes.push(`stopped at the cap of ${spec.maxModelCalls} model call(s)`);
          outcome = "gave_up";
        }
      } finally {
        clearTimeout(deadline);
        options.signal?.removeEventListener("abort", onAbort);
      }
      if (stopped !== null) outcome = stopped;

      append({ kind: "job_ended", at: now(), outcome, modelCalls: calls, tokensSpent: tokens, notes });
      const report: JobReport = { task: spec.title, outcome, modelCalls: calls, toolRuns, tokensSpent: tokens, evidenceIds: pack?.ids ?? [], notes };
      return { ok: true, report };
    },
  };
}


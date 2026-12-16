import { performance } from "node:perf_hooks";
import { z } from "zod";
import type { GatewayResult, ModelCall, ModelGateway } from "../../07-tool-loop/src/gateway.js";
import type { TracePort } from "../../07-tool-loop/src/trace.js";
import type { GpuMeasurement, GpuMeter } from "./gpu-meter.js";
import { ModelProfileSchema, Sha256Schema } from "../../07-tool-loop/src/model-profile.js";

const Count = z.number().int().nonnegative();
const ToolCall = z.strictObject({ id: z.string().min(1), name: z.string().min(1), input: z.unknown() });
const CallSchema = z.strictObject({
  transcript: z.array(z.discriminatedUnion("from", [
    z.strictObject({ from: z.literal("operator"), text: z.string() }),
    z.strictObject({ from: z.literal("model"), text: z.string(), calls: z.array(ToolCall) }),
    z.strictObject({ from: z.literal("tools"), results: z.array(z.strictObject({
      id: z.string().min(1), output: z.string(), failed: z.boolean(),
    })) }),
  ])),
  maxTokens: z.number().int().positive(),
  tools: z.array(z.strictObject({
    name: z.string().min(1), description: z.string(),
    inputSchema: z.strictObject({
      type: z.literal("object"), properties: z.record(z.string(), z.unknown()), required: z.array(z.string()),
    }),
  })),
});
const ResultSchema = z.discriminatedUnion("ok", [
  z.strictObject({ ok: z.literal(true), reply: z.strictObject({
    text: z.string(), calls: z.array(ToolCall),
    stop: z.enum(["completed", "hit_length_cap", "hit_stop_sequence", "wants_tool"]),
    usage: z.strictObject({ inputTokens: Count, outputTokens: Count }),
    requestId: z.string().nullable(),
  }) }),
  z.strictObject({ ok: z.literal(false), failure: z.discriminatedUnion("kind", [
    z.strictObject({ kind: z.literal("throttled"), retryAfterMs: z.number().nonnegative().nullable() }),
    z.strictObject({ kind: z.literal("aborted"), partialText: z.string() }),
    z.strictObject({ kind: z.literal("transport"), detail: z.string() }),
    z.strictObject({ kind: z.literal("rejected"), status: Count, detail: z.string() }),
    z.strictObject({ kind: z.literal("malformed_reply"), issues: z.array(z.string()) }),
  ]) }),
]);
const RecordedCallSchema = z.strictObject({
  call: CallSchema,
  result: ResultSchema,
  wallMs: z.number().nonnegative(),
  gpuSeconds: z.number().nonnegative().nullable(),
  gpuSamples: Count.optional(),
  gpuMeasurement: z.literal("sampled_device_busy").optional(),
});
export type RecordedCall = z.infer<typeof RecordedCallSchema>;

/** JSON read from disk crosses a new boundary even if we wrote it originally. */
export const RecordingSchema = z.strictObject({
  measurement: z.literal("model measurement"),
  /** The benchmark's hash. Present only when the calls are a benchmark trial. */
  hash: Sha256Schema.optional(),
  profileHash: Sha256Schema,
  profile: ModelProfileSchema,
  calls: z.array(RecordedCallSchema),
});

/** Records every outcome, including malformed replies, aborts and transport failures. */
export class RecordingGateway implements ModelGateway {
  readonly calls: RecordedCall[] = [];
  constructor(
    private readonly inner: ModelGateway,
    private readonly trace?: TracePort,
    private readonly gpu?: GpuMeter,
  ) {}

  async complete(...args: Parameters<ModelGateway["complete"]>): Promise<GatewayResult> {
    const began = performance.now();
    const stopGpu = this.gpu?.start();
    let result: GatewayResult;
    let measured: GpuMeasurement | undefined;
    try { result = await this.inner.complete(...args); }
    finally { measured = stopGpu?.(); }
    const wallMs = performance.now() - began;
    const timing = {
      wallMs, gpuSeconds: measured?.gpuSeconds ?? null,
      ...(measured ? { gpuSamples: measured.gpuSamples, gpuMeasurement: "sampled_device_busy" as const } : {}),
    };
    this.calls.push({ call: structuredClone(args[0]), result, ...timing });
    this.trace?.append({ kind: "model_timing", at: Date.now(), call: this.calls.length, ...timing });
    return result;
  }
}

/** Strict request matching makes a recording a replay, not an unrelated fake answer. */
export class ReplayGateway implements ModelGateway {
  private index = 0;
  private readonly calls: RecordedCall[];
  constructor(calls: unknown) {
    this.calls = z.array(RecordedCallSchema).parse(calls);
  }
  static fromRecording(raw: unknown): ReplayGateway {
    return new ReplayGateway(RecordingSchema.parse(raw).calls);
  }
  async complete(call: ModelCall): Promise<GatewayResult> {
    const next = this.calls[this.index++];
    if (!next || JSON.stringify(next.call) !== JSON.stringify(call)) throw new Error("recording request mismatch");
    return structuredClone(next.result);
  }
}

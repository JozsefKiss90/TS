import { z } from "zod";

export const Sha256Schema = z.string().regex(/^sha256:[0-9a-f]{64}$/);

/** Public provenance only. Credentials and workstation paths never belong in a trace. */
export const ModelProfileSchema = z.strictObject({
  id: z.string().min(1),
  model: z.string().min(1),
  ggufSha256: Sha256Schema,
  quant: z.string().min(1),
  runtimeBuild: z.string().min(1),
  chatTemplateSha256: Sha256Schema,
  contextTokens: z.number().int().positive(),
  sampling: z.strictObject({
    temperature: z.number().nonnegative(),
    topP: z.number().positive().max(1),
    topK: z.number().int().nonnegative(),
    minP: z.number().min(0).max(1),
  }),
  seed: z.number().int().nonnegative(),
});

export type ModelProfile = z.infer<typeof ModelProfileSchema>;

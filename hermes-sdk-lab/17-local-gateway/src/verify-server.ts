import { createHash } from "node:crypto";
import { z } from "zod";
import type { ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import { localEndpoint } from "./profile.js";

/** Read-only preflight; never start, stop, reconfigure or wait for another user's slot. */
export async function verifyLocalServer(
  baseUrl: string, apiKey: string, profile: ModelProfile, http: typeof fetch = fetch,
): Promise<void> {
  const endpoint = localEndpoint(baseUrl);
  const read = async (path: string): Promise<unknown> => {
    const response = await http(new URL(path, endpoint), {
      redirect: "error", headers: { authorization: `Bearer ${apiKey}` },
      signal: AbortSignal.timeout(5000),
    });
    if (!response.ok) throw new Error(`local server preflight: HTTP ${response.status}`);
    return response.json();
  };
  const props = z.object({
    build_info: z.string(), chat_template: z.string(), model_path: z.string(),
    total_slots: z.number().int(),
    default_generation_settings: z.object({ n_ctx: z.number().int() }),
  }).parse(await read("/props"));
  const templateHash = `sha256:${createHash("sha256").update(props.chat_template).digest("hex")}`;
  if (props.build_info !== profile.runtimeBuild || templateHash !== profile.chatTemplateSha256 ||
      props.default_generation_settings.n_ctx !== profile.contextTokens ||
      !props.model_path.split(/[\\/]/).at(-1)?.startsWith(`${profile.model}-`)) {
    throw new Error("local server does not match the pinned build, template, context or model filename");
  }
  if (props.total_slots !== 1) throw new Error("live benchmark requires exactly one server slot");
  const slots = z.array(z.object({ is_processing: z.boolean() })).length(1).parse(await read("/slots"));
  if (slots.some((slot) => slot.is_processing)) throw new Error("local GPU slot is busy; no inference started");
  // The HTTP server does not attest its GGUF checksum. The external qualified
  // profile still supplies that pin; verify the file separately when deploying.
}

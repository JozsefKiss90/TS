import { createHash } from "node:crypto";
import { expect, it, vi } from "vitest";
import type { ModelProfile } from "../../07-tool-loop/src/model-profile.js";
import { verifyLocalServer } from "../src/verify-server.js";

const profile: ModelProfile = {
  id: "local-test", model: "test-model", ggufSha256: `sha256:${"a".repeat(64)}`, quant: "test",
  runtimeBuild: "test-build", chatTemplateSha256: `sha256:${createHash("sha256").update("test-template").digest("hex")}`,
  contextTokens: 4096, seed: 42, sampling: { temperature: 0, topP: 1, topK: 0, minP: 0 },
};
const props = {
  build_info: "test-build", chat_template: "test-template", model_path: "/models/test-model-Q4.gguf",
  total_slots: 1, default_generation_settings: { n_ctx: 4096 },
};
const httpFor = (overrides = {}, busy = false) => vi.fn<typeof fetch>(async (url) =>
  Response.json(String(url).endsWith("/props") ? { ...props, ...overrides } : [{ is_processing: busy }]));

it("checks local read-only metadata before starting inference", async () => {
  const http = httpFor();
  await verifyLocalServer("http://127.0.0.1:8081/v1", "secret", profile, http);
  expect(http.mock.calls.map(([url]) => String(url))).toEqual([
    "http://127.0.0.1:8081/props", "http://127.0.0.1:8081/slots",
  ]);
  expect(http.mock.calls.every(([, options]) => options?.redirect === "error")).toBe(true);
});

it.each([
  { build_info: "different" }, { chat_template: "different" },
  { default_generation_settings: { n_ctx: 1024 } }, { model_path: "/models/other-model.gguf" },
  { total_slots: 2 },
])("refuses a mismatched runtime", async (overrides) => {
  await expect(verifyLocalServer("http://127.0.0.1:8081", "secret", profile, httpFor(overrides))).rejects.toThrow();
});

it("refuses a busy slot without queuing an inference request", async () => {
  const http = httpFor({}, true);
  await expect(verifyLocalServer("http://127.0.0.1:8081", "secret", profile, http)).rejects.toThrow("busy");
  expect(http).toHaveBeenCalledTimes(2);
});

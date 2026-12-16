import { createHash } from "node:crypto";
import { ModelProfileSchema, type ModelProfile } from "../../07-tool-loop/src/model-profile.js";

/** Parse first to give canonical property order and reject missing pins. */
export function profileHash(raw: ModelProfile): string {
  const profile = ModelProfileSchema.parse(raw);
  return `sha256:${createHash("sha256").update(JSON.stringify(profile)).digest("hex")}`;
}

/** Literal loopback only: no DNS resolution, redirect or cloud fallback. */
export function localEndpoint(base: string): URL {
  const url = new URL(base);
  if (url.protocol !== "http:" || !["127.0.0.1", "[::1]"].includes(url.hostname) ||
      url.username || url.password || url.search || url.hash ||
      !["/", "/v1", "/v1/"].includes(url.pathname)) {
    throw new Error("local model endpoint must be an HTTP loopback /v1 URL");
  }
  return new URL("/v1/chat/completions", url);
}

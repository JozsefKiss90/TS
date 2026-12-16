import type { CallProgress } from "../../07-tool-loop/src/gateway.js";

/**
 * A progress listener that aborts the call once `limit` characters have
 * streamed. Reasoning characters count: the adapter reports them as progress.
 * The capture uses it live, and the fixture test uses it to replay the same
 * abort at the same point.
 */
export function abortAfterChars(controller: AbortController, limit: number): (progress: CallProgress) => void {
  let seen = 0;
  return (progress) => {
    if (progress.kind !== "text") return;
    seen += progress.chars;
    if (seen >= limit) controller.abort();
  };
}

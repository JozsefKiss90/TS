import { expect, it } from "vitest";
import { recordingFetch, type WireExchange } from "../src/wire-recorder.js";

it("captures wire bytes and status, but never authorization headers", async () => {
  const exchanges: WireExchange[] = [];
  const http = recordingFetch((wire) => exchanges.push(wire), async () =>
    new Response("data: héllo\n\n", { headers: { "content-type": "text/event-stream" } }));
  const response = await http("http://127.0.0.1:8081", {
    body: '{"model":"test"}', headers: { authorization: "Bearer secret" },
  });
  expect(await response.text()).toBe("data: héllo\n\n");
  expect(exchanges).toEqual([{
    requestBody: '{"model":"test"}', status: 200, contentType: "text/event-stream",
    responseBody: "data: héllo\n\n", complete: true,
  }]);
  expect(JSON.stringify(exchanges)).not.toContain("secret");
});

it("captures partial bytes when the consumer cancels", async () => {
  const exchanges: WireExchange[] = [];
  const http = recordingFetch((wire) => exchanges.push(wire), async () =>
    new Response(new ReadableStream({
      start(controller) { controller.enqueue(new TextEncoder().encode("partial")); },
    })));
  const response = await http("http://127.0.0.1:8081");
  const reader = response.body!.getReader();
  await reader.read();
  await reader.cancel();
  expect(exchanges).toHaveLength(1);
  expect(exchanges[0]).toMatchObject({ responseBody: "partial", complete: false });
});

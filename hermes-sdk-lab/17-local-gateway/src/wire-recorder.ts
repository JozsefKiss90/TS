/** Capture response bytes as consumed, including a partial cancelled stream. No auth headers. */
export interface WireExchange {
  requestBody: string;
  status: number;
  contentType: string | null;
  responseBody: string;
  complete: boolean;
}

export function recordingFetch(save: (exchange: WireExchange) => void, http: typeof fetch = fetch): typeof fetch {
  return async (url, init) => {
    const response = await http(url, init);
    const reader = response.body?.getReader();
    const decoder = new TextDecoder();
    const exchange: WireExchange = {
      requestBody: String(init?.body ?? ""), status: response.status,
      contentType: response.headers.get("content-type"), responseBody: "", complete: false,
    };
    let saved = false;
    const finish = (complete: boolean): void => {
      if (saved) return;
      saved = true;
      exchange.responseBody += decoder.decode();
      exchange.complete = complete;
      save(exchange);
    };
    if (!reader) {
      finish(true);
      return response;
    }
    return new Response(new ReadableStream<Uint8Array>({
      async pull(controller) {
        try {
          const next = await reader.read();
          if (next.done) {
            finish(true);
            reader.releaseLock();
            controller.close();
          } else {
            exchange.responseBody += decoder.decode(next.value, { stream: true });
            controller.enqueue(next.value);
          }
        } catch (error) {
          finish(false);
          reader.releaseLock();
          controller.error(error);
        }
      },
      async cancel() {
        // The gateway stops reading at `data: [DONE]` and cancels the rest.
        // That stream is complete; one cancelled before [DONE] is not.
        try { await reader.cancel(); }
        finally { finish(/data: \[DONE\]\s*$/.test(exchange.responseBody)); reader.releaseLock(); }
      },
    }), { status: response.status, statusText: response.statusText, headers: response.headers });
  };
}

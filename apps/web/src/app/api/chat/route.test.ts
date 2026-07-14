import { afterEach, describe, expect, it, vi } from "vitest";

import { POST } from "./route";

function createBackendSseResponse(parts: string[]) {
  const encoder = new TextEncoder();

  return new Response(
    new ReadableStream({
      start(controller) {
        for (const part of parts) {
          controller.enqueue(encoder.encode(part));
        }
        controller.close();
      }
    }),
    {
      status: 200,
      headers: {
        "Content-Type": "text/event-stream"
      }
    }
  );
}

async function readResponseText(response: Response) {
  return await response.text();
}

describe("POST /api/chat", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("adapts the real Agent Stream into the AI SDK UI message stream protocol", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      createBackendSseResponse([
        'event: message_start\ndata: {"messageId":"assistant-live-1"}\n\n',
        'event: text_delta\ndata: {"delta":"Real "}\n\n',
        'event: text_delta\ndata: {"delta":"Azure "}\n\n',
        'event: text_delta\ndata: {"delta":"reply"}\n\n',
        'event: message_end\ndata: {"finishReason":"stop"}\n\n'
      ])
    );
    vi.stubGlobal(
      "fetch",
      fetchMock
    );

    const request = new Request("http://localhost:3000/api/chat", {
      method: "POST",
      body: JSON.stringify({
        messages: [
          {
            id: "user-1",
            role: "user",
            parts: [{ type: "text", text: "Hello there" }]
          }
        ]
      }),
      headers: {
        "Content-Type": "application/json"
      }
    });

    const response = await POST(request);
    const body = await readResponseText(response);

    expect(response.status).toBe(200);
    expect(response.headers.get("x-vercel-ai-ui-message-stream")).toBe("v1");
    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/chat",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({
          messages: [
            {
              id: "user-1",
              role: "user",
              parts: [{ type: "text", text: "Hello there" }]
            }
          ]
        })
      })
    );
    expect(body).toContain('"type":"start"');
    expect(body).toContain('"type":"text-delta"');
    expect(body).toContain("Real ");
    expect(body).toContain("Azure ");
    expect(body).toContain("reply");
    expect(body).toContain("data: [DONE]");
  });
});

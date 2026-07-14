import {
  createUIMessageStream,
  createUIMessageStreamResponse,
  type UIMessage
} from "ai";

import { getAgentBackendUrl } from "../../../lib/agent-backend";
import { forwardAgentStream } from "../../../lib/agent-stream";

export const maxDuration = 30;

export async function POST(request: Request) {
  const { messages } = (await request.json()) as {
    messages: UIMessage[];
  };
  const backendUrl = getAgentBackendUrl();

  const backendResponse = await fetch(`${backendUrl}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "text/event-stream"
    },
    body: JSON.stringify({ messages }),
    cache: "no-store"
  });

  if (!backendResponse.ok || !backendResponse.body) {
    return Response.json(
      {
        error: `Agent Backend chat stream failed with ${backendResponse.status}.`,
        backendUrl
      },
      { status: 502 }
    );
  }

  const stream = createUIMessageStream<UIMessage>({
    execute: async ({ writer }) => {
      await forwardAgentStream(backendResponse.body as ReadableStream<Uint8Array>, writer);
    },
    onError: (error) =>
      error instanceof Error ? error.message : "The Agent Stream failed."
  });

  return createUIMessageStreamResponse({
    stream,
    headers: {
      "Cache-Control": "no-store"
    }
  });
}

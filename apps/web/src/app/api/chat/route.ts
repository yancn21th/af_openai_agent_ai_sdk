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
  let backendResponse: Response;

  try {
    backendResponse = await fetch(`${backendUrl}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "text/event-stream"
      },
      body: JSON.stringify({ messages }),
      cache: "no-store"
    });
  } catch (error) {
    return Response.json(
      {
        error:
          error instanceof Error
            ? error.message
            : "The BFF could not reach the Agent Backend.",
        backendUrl
      },
      { status: 503 }
    );
  }

  if (!backendResponse.ok || !backendResponse.body) {
    let backendError = `Agent Stream request failed with ${backendResponse.status}.`;

    try {
      const payload = (await backendResponse.json()) as {
        error?: string;
      };

      if (payload.error) {
        backendError = payload.error;
      }
    } catch {}

    return Response.json(
      {
        error: backendError,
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

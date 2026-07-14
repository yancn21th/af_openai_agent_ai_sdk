import type { UIMessage, UIMessageStreamWriter } from "ai";

type AgentStreamEvent =
  | {
      event: "message_start";
      data: {
        messageId: string;
      };
    }
  | {
      event: "text_delta";
      data: {
        delta: string;
      };
    }
  | {
      event: "message_end";
      data: {
        finishReason?: "stop";
      };
    }
  | {
      event: "error";
      data: {
        message: string;
      };
    };

function parseSseEvent(rawEvent: string): AgentStreamEvent | null {
  const lines = rawEvent
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean);

  if (lines.length === 0) {
    return null;
  }

  let eventName = "";
  const dataLines: string[] = [];

  for (const line of lines) {
    if (line.startsWith("event:")) {
      eventName = line.slice("event:".length).trim();
      continue;
    }

    if (line.startsWith("data:")) {
      dataLines.push(line.slice("data:".length).trim());
    }
  }

  if (!eventName || dataLines.length === 0) {
    return null;
  }

  return {
    event: eventName,
    data: JSON.parse(dataLines.join("\n"))
  } as AgentStreamEvent;
}

async function processSseEvent(
  rawEvent: string,
  writer: UIMessageStreamWriter<UIMessage>,
  state: {
    messageId: string | null;
    textId: string | null;
  }
) {
  const parsedEvent = parseSseEvent(rawEvent);
  if (!parsedEvent) {
    return;
  }

  switch (parsedEvent.event) {
    case "message_start": {
      state.messageId = parsedEvent.data.messageId;
      state.textId = `${parsedEvent.data.messageId}-text`;

      writer.write({
        type: "start",
        messageId: parsedEvent.data.messageId
      });
      writer.write({
        type: "text-start",
        id: state.textId
      });
      return;
    }

    case "text_delta": {
      if (!state.textId) {
        throw new Error("Agent Stream sent text before message_start.");
      }

      writer.write({
        type: "text-delta",
        id: state.textId,
        delta: parsedEvent.data.delta
      });
      return;
    }

    case "message_end": {
      if (!state.textId) {
        throw new Error("Agent Stream ended before message_start.");
      }

      writer.write({
        type: "text-end",
        id: state.textId
      });
      writer.write({
        type: "finish",
        finishReason: "stop"
      });
      return;
    }

    case "error": {
      throw new Error(parsedEvent.data.message);
    }
  }
}

export async function forwardAgentStream(
  stream: ReadableStream<Uint8Array>,
  writer: UIMessageStreamWriter<UIMessage>
) {
  const reader = stream.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  const state = {
    messageId: null as string | null,
    textId: null as string | null
  };

  while (true) {
    const { done, value } = await reader.read();

    if (done) {
      break;
    }

    buffer += decoder.decode(value, { stream: true });

    let boundaryIndex = buffer.indexOf("\n\n");
    while (boundaryIndex >= 0) {
      const rawEvent = buffer.slice(0, boundaryIndex);
      buffer = buffer.slice(boundaryIndex + 2);
      await processSseEvent(rawEvent, writer, state);
      boundaryIndex = buffer.indexOf("\n\n");
    }
  }

  buffer += decoder.decode();
  if (buffer.trim()) {
    await processSseEvent(buffer, writer, state);
  }
}

# Chat POC

This context describes the minimal end-to-end chat proof of concept in this repository. It exists to keep the architecture vocabulary precise while we shape the Python agent backend and Next.js client.

## Language

**Web Client**:
The Next.js chat interface rendered in the browser. It is responsible for collecting user input and rendering the streamed assistant response.
_Avoid_: frontend, page, UI app

**BFF**:
The server-side Next.js route layer between the browser and the Python service. It forwards chat requests and streams results back to the Web Client, but does not call Azure OpenAI directly.
_Avoid_: backend, API server

**Agent Backend**:
The Python FastAPI service that owns the OpenAI Agents integration and the Azure OpenAI model configuration. All model-facing logic lives here.
_Avoid_: API route, frontend backend

**Streamed Turn**:
A single chat exchange whose assistant response is delivered incrementally from the Agent Backend to the Web Client. The user experiences one reply growing over time instead of waiting for a completed message.
_Avoid_: response payload, completion result

**Ephemeral Conversation**:
A chat conversation whose full message history is sent by the Web Client on each request and is not persisted by the BFF or Agent Backend. State exists only for the lifetime of the active browser session.
_Avoid_: session store, chat history database

**Agent Stream**:
The server-sent event stream emitted by the Agent Backend for one Streamed Turn. The BFF adapts this stream into the format consumed by the Web Client.
_Avoid_: websocket session, direct browser stream

**Local Demo**:
The proof of concept usage mode where a single developer runs the system locally without authentication or multi-user isolation. Its purpose is end-to-end validation, not production access control.
_Avoid_: shared environment, production tenant

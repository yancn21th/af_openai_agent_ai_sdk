# 02 — Deliver a stubbed Streamed Turn through the full chain

**What to build:** a complete Streamed Turn where the Web Client submits an Ephemeral Conversation, the BFF forwards it to the Agent Backend, the Agent Backend emits a stub Agent Stream over SSE, and the Web Client renders the streamed assistant reply incrementally.

**Blocked by:** 01 — Establish the Local Demo skeleton and health check

**Status:** ready-for-agent

- [ ] Submitting a chat message from the Web Client creates a Streamed Turn that traverses the BFF and Agent Backend end to end.
- [ ] The Agent Backend returns a deterministic stub Agent Stream over SSE for one request.
- [ ] The Web Client renders the assistant reply incrementally rather than waiting for a single completed response.


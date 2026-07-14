# 03 — Replace the stub stream with a real Azure OpenAI Agent

**What to build:** the same Streamed Turn behavior as the previous ticket, but backed by a real single text Agent in the Agent Backend using Azure OpenAI through the Python OpenAI Agents SDK in chat-completions-compatible mode.

**Blocked by:** 02 — Deliver a stubbed Streamed Turn through the full chain

**Status:** ready-for-agent

- [ ] The Agent Backend reads Azure OpenAI configuration from environment variables rather than hard-coded values.
- [ ] A submitted Ephemeral Conversation produces a real assistant response from a single text Agent instead of a stub response.
- [ ] The streamed chat experience in the Web Client remains intact when the Agent Backend is switched from stub output to Azure OpenAI.


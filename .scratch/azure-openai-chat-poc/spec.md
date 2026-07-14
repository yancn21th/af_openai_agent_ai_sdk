# End-to-End Chat POC with Next.js, AI SDK, Python Agents, and Azure OpenAI

Status: ready-for-agent

## Problem Statement

The project needs a minimal Local Demo that proves the full chat flow works from a browser-based Web Client to an Azure OpenAI-backed Agent Backend. Right now the repository does not contain an application scaffold, so there is no working proof that Next.js, AI SDK, a Python OpenAI Agents integration, and Azure OpenAI can operate together as one Streamed Turn experience.

## Solution

Build a single-context chat proof of concept with a Next.js App Router Web Client, a Next.js BFF chat route, and a Python FastAPI Agent Backend. The Web Client will send an Ephemeral Conversation to the BFF, the BFF will forward it to the Agent Backend, and the Agent Backend will run a single text Agent against Azure OpenAI using the OpenAI Agents SDK in chat-completions-compatible mode. The assistant response will return as an Agent Stream that is adapted by the BFF and rendered incrementally in the Web Client.

## User Stories

1. As a developer, I want to start the Web Client and Agent Backend locally, so that I can validate the entire Local Demo on my machine.
2. As a developer, I want the repository to contain a clear minimal structure for both applications, so that I can understand where the Web Client and Agent Backend responsibilities live.
3. As a developer, I want the Web Client to show a simple IM-style chat screen, so that I can verify the product shape without unrelated UI work.
4. As a developer, I want to type a message in the Web Client and submit it, so that I can trigger a Streamed Turn.
5. As a developer, I want the Web Client to optimistically show my submitted message, so that the chat interaction feels immediate.
6. As a developer, I want the Web Client to render the assistant reply incrementally, so that I can confirm streaming works end to end.
7. As a developer, I want the BFF to own the browser-facing chat endpoint, so that the browser never needs direct Azure OpenAI configuration.
8. As a developer, I want all model-facing logic to stay inside the Agent Backend, so that the architecture matches the intended separation of concerns.
9. As a developer, I want the BFF to forward the Ephemeral Conversation to the Agent Backend, so that no database or server-side persistence is required for the POC.
10. As a developer, I want the Agent Backend to accept the current conversation history in one request, so that each Streamed Turn is self-contained.
11. As a developer, I want the Agent Backend to use a single text Agent, so that the POC proves the core chain without tool or handoff complexity.
12. As a developer, I want the Agent Backend to stream assistant output as SSE, so that the transport is simple and easy for the BFF to adapt.
13. As a developer, I want the BFF to adapt the Agent Stream into the format consumed by the Web Client, so that AI SDK can be used naturally on the frontend.
14. As a developer, I want Azure OpenAI credentials and deployment settings to be read from environment variables, so that no secrets are hard-coded into the repository.
15. As a developer, I want the Agent Backend to use an Azure OpenAI path compatible with the OpenAI Agents SDK, so that the POC can work against Azure rather than OpenAI-hosted endpoints.
16. As a developer, I want a failure in the Agent Backend to surface as a visible chat error state, so that troubleshooting is possible during local testing.
17. As a developer, I want the BFF to fail fast when the Agent Backend is unreachable, so that infrastructure misconfiguration is obvious.
18. As a developer, I want a minimal health or readiness surface on the Agent Backend, so that I can quickly confirm the Python service is running before testing chat.
19. As a developer, I want local setup documentation for both apps, so that another engineer can run the POC without reverse engineering the repo.
20. As a developer, I want the repository to document the core architecture terms, so that future work uses the same vocabulary for Web Client, BFF, Agent Backend, and Streamed Turn.
21. As a developer, I want the main behavior tested at the BFF chat seam, so that the highest-value contract is verified with the fewest seams.
22. As a developer, I want a thin contract test around the Agent Backend streaming endpoint, so that the BFF does not depend on an undocumented stream shape.
23. As a developer, I want the Local Demo to run without authentication, so that access-control work does not block the architecture proof.
24. As a developer, I want the Local Demo to run without multi-user isolation, so that the POC stays focused on one browser session.
25. As a developer, I want the Local Demo to avoid persistence, so that I can iterate on the integration without introducing database setup.
26. As a future implementer, I want the POC boundaries to be explicit about what is out of scope, so that I do not accidentally grow this into a production chat system during initial delivery.

## Implementation Decisions

- The solution is a single repository containing two applications: a Web Client application and an Agent Backend application. The repository remains single-context from a domain-documentation perspective.
- The Web Client uses Next.js App Router with TypeScript.
- The Web Client experience is a simple IM-style chat interface with a message list, a text input, submit behavior, loading state, and visible error state.
- The BFF is implemented as a Next.js server route that is the only browser-facing chat API in the POC.
- The BFF owns protocol adaptation. It receives Web Client chat requests, calls the Agent Backend over HTTP, consumes the Agent Stream, and returns a frontend-friendly stream for AI SDK.
- The Agent Backend is implemented as a Python FastAPI service.
- The Agent Backend owns all Azure OpenAI configuration and all OpenAI Agents SDK usage.
- The Agent Backend uses a single text Agent with fixed instructions and no tools, no handoffs, and no multi-agent orchestration.
- The Agent Backend accepts the full Ephemeral Conversation in each request rather than reconstructing state from persistence.
- The Agent Backend emits SSE for a single Streamed Turn. Event naming can be minimal as long as the BFF can deterministically distinguish text deltas, completion, and terminal error conditions.
- The Azure OpenAI integration should favor the OpenAI Agents SDK path that is compatible with chat completions rather than assuming full Responses API support.
- The Local Demo runs as a local-only, single-user, unauthenticated system.
- Environment configuration is explicit and split by responsibility: the Web Client and BFF need the Agent Backend base URL, while the Agent Backend needs Azure OpenAI endpoint, deployment, API version, and credentials.
- The POC should include a minimal local developer workflow for installing dependencies, starting both services, and exercising the chat path.
- Error handling should be deliberately simple: configuration errors, unreachable backend errors, and model invocation failures should all surface clearly enough for local debugging without introducing production-grade recovery logic.
- The preferred seam for behavior tests is the BFF chat endpoint because it captures the most important external contract in one place.
- A secondary, thin contract test should validate that the Agent Backend streaming endpoint produces the expected stream shape for one Streamed Turn.
- No database, session store, message persistence, or cross-request conversation memory is introduced in this phase.
- No shared backend-for-frontend business layer is required unless implementation pressure proves that one seam is insufficient.

## Testing Decisions

- A good test verifies external behavior at the highest practical seam and avoids asserting internal implementation details such as hook structure, framework internals, or SDK-private objects.
- The primary tests should exercise the BFF chat endpoint by providing an Ephemeral Conversation input and asserting that a valid streamed assistant response is returned to the Web Client-facing contract.
- The secondary tests should exercise the Agent Backend streaming contract and assert that one request produces ordered stream output with text deltas and a clean terminal condition.
- The Web Client should receive at least one user-facing behavior test that covers rendering submitted messages, showing streamed assistant output, and surfacing an error state.
- Because the repository is currently greenfield, there is no in-repo prior art to mirror. Tests should therefore establish the new default style for this codebase: contract-first, behavior-focused, and minimal in seam count.
- Test doubles should be introduced at the highest useful point. Prefer stubbing the Agent Backend behind the BFF tests and stubbing the Azure-facing model layer behind the Agent Backend tests rather than mocking lower-level framework internals.

## Out of Scope

This spec does not include authentication, authorization, multi-user support, persistent chat history, a database, production deployment, observability infrastructure, tools, handoffs, multi-agent orchestration, file uploads, rich message types, retries, rate limiting, moderation workflows, advanced prompt management, or polished product design beyond a simple IM-style interface. It also does not require direct browser access to Azure OpenAI, since all model-facing logic belongs in the Agent Backend.

## Further Notes

- The current repository is effectively empty, so this POC will also establish the initial application scaffolding and local development conventions.
- The domain glossary already defines Web Client, BFF, Agent Backend, Streamed Turn, Ephemeral Conversation, Agent Stream, and Local Demo. Implementation and documentation should reuse those exact terms.
- The spec is ready for implementation without further grilling because the main architectural branches were already resolved in the conversation.

# 04 — Harden the Local Demo with errors, tests, and run docs

**What to build:** a Local Demo that clearly surfaces backend or model failures to the Web Client, documents how to run the system locally, and includes behavior-focused tests at the BFF seam plus a thin Agent Backend stream contract test.

**Blocked by:** 03 — Replace the stub stream with a real Azure OpenAI Agent

**Status:** ready-for-agent

- [ ] The Web Client shows a visible error state when the Agent Backend is unreachable or the Agent Backend fails to complete a Streamed Turn.
- [ ] The BFF chat seam has behavior-focused test coverage for the main Streamed Turn contract, and the Agent Backend has a thin contract test for Agent Stream output.
- [ ] The repository documents the local setup, required environment variables, and startup steps needed to run the Local Demo.


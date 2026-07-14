# Chat POC

Minimal Local Demo for a browser-based `Web Client`, a Next.js `BFF`, and a Python `Agent Backend`.

## Structure

- `apps/web` — Next.js App Router `Web Client` and `BFF`
- `apps/agent-backend` — FastAPI `Agent Backend`

## Environment files

The Local Demo uses two environment files with different responsibilities:

- `apps/web/.env.local` — browser-safe and BFF-side settings
- `.env` at the repo root — Azure OpenAI settings for the `Agent Backend`

### `apps/web/.env.local`

Start from `apps/web/.env.example`:

```bash
cp apps/web/.env.example apps/web/.env.local
```

Supported variables:

- `AGENT_BACKEND_URL` — base URL that the `BFF` uses to call the `Agent Backend`

### `.env` for the Agent Backend

Start from `apps/agent-backend/.env.example`:

```bash
cp apps/agent-backend/.env.example .env
```

Preferred Azure OpenAI variables:

- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_VERSION`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`

Legacy fallback names that still work in this repo:

- `LLM_API_KEY`
- `LLM_API_BASE`
- `LLM_API_VERSION`
- `LLM_MODEL`

## Local setup

1. Create a Python virtual environment and install the backend:
   `python3 -m venv .venv && source .venv/bin/activate && python -m pip install --upgrade pip && pip install "apps/agent-backend[dev]"`
2. Install the web workspace dependencies:
   `npm install`
3. Copy `apps/web/.env.example` to `apps/web/.env.local`
4. Copy `apps/agent-backend/.env.example` to `.env`
5. Fill in the Azure OpenAI values in `.env`

## Run the Local Demo

Start the Agent Backend in one terminal:

```bash
npm run dev:backend
```

Start the Web Client in a second terminal:

```bash
npm run dev:web
```

Then open `http://localhost:3000`.

Expected behavior:

- The page shows a simple IM-style `Web Client`
- The status card should report that the `Agent Backend` is reachable
- Sending a message should stream a real Azure OpenAI response into the chat thread
- If the backend is unreachable or a Streamed Turn fails, the page should show a visible error state

## Quick checks

Health checks:

- `curl http://127.0.0.1:8000/health`
- `curl http://127.0.0.1:3000/api/agent-health`

Chat checks:

- `curl -N -H 'Content-Type: application/json' -d '{"messages":[{"id":"user-1","role":"user","parts":[{"type":"text","text":"Say hello from the Local Demo."}]}]}' http://127.0.0.1:3000/api/chat`

## Checks

- Web tests: `npm run test:web`
- Backend tests: `source .venv/bin/activate && npm run test:backend`
- Web build: `npm run build:web`

## Troubleshooting

- If `npm run dev:backend` fails immediately, make sure the Python dependencies were installed into `.venv`.
- If the status card says the backend is unavailable, verify that `.env` exists at the repo root and `AGENT_BACKEND_URL` points to the running FastAPI server.
- If the health checks pass but chat fails, confirm the Azure OpenAI endpoint, deployment, API version, and API key in `.env`.

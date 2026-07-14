# Chat POC

Minimal Local Demo for a browser-based `Web Client`, a Next.js `BFF`, and a Python `Agent Backend`.

## Structure

- `apps/web` — Next.js App Router chat shell and BFF routes
- `apps/agent-backend` — FastAPI service with health and future agent integration

## Local setup

1. Create a Python virtual environment and install the backend:
   `python3 -m venv .venv && source .venv/bin/activate && python -m pip install --upgrade pip && pip install "apps/agent-backend[dev]"`
2. Install the web workspace dependencies:
   `npm install`
3. Copy the web environment example:
   `cp apps/web/.env.example apps/web/.env.local`
4. Copy the backend environment example and fill in your Azure OpenAI settings:
   `cp apps/agent-backend/.env.example .env`

## Run the Local Demo

Start the Agent Backend in one terminal:

```bash
npm run dev:backend
```

Start the Web Client in a second terminal:

```bash
npm run dev:web
```

Then open `http://localhost:3000`. The page shows a simple IM shell and a backend status badge powered by the BFF health check.

## Checks

- Web tests: `npm run test:web`
- Backend tests: `source .venv/bin/activate && npm run test:backend`

#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

backend_pid=""
web_pid=""
exit_code=0

backend_cmd=(
  ./.venv/bin/python
  -m
  uvicorn
  agent_backend.main:app
  --app-dir
  apps/agent-backend/src
  --host
  127.0.0.1
  --port
  8000
  --env-file
  .env
)

if [[ "${BACKEND_RELOAD:-0}" == "1" ]]; then
  backend_cmd+=(--reload)
fi

cleanup() {
  if [[ -n "$backend_pid" ]] && kill -0 "$backend_pid" 2>/dev/null; then
    kill "$backend_pid" 2>/dev/null || true
  fi

  if [[ -n "$web_pid" ]] && kill -0 "$web_pid" 2>/dev/null; then
    kill "$web_pid" 2>/dev/null || true
  fi
}

trap cleanup EXIT INT TERM

echo "Starting Agent Backend on http://127.0.0.1:8000"
if [[ "${BACKEND_RELOAD:-0}" == "1" ]]; then
  echo "Backend reload mode is enabled."
else
  echo "Backend reload mode is disabled by default for a more stable combined startup."
  echo "Use BACKEND_RELOAD=1 ./dev.sh if you want uvicorn reload mode."
fi

"${backend_cmd[@]}" &
backend_pid=$!

echo "Starting Web Client on http://127.0.0.1:3000"
npm run dev:web &
web_pid=$!

while true; do
  if ! kill -0 "$backend_pid" 2>/dev/null; then
    wait "$backend_pid" || exit_code=$?
    echo "Agent Backend exited."
    break
  fi

  if ! kill -0 "$web_pid" 2>/dev/null; then
    wait "$web_pid" || exit_code=$?
    echo "Web Client exited."
    break
  fi

  sleep 1
done

exit "$exit_code"

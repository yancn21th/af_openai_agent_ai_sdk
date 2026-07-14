"use client";

import { useEffect, useState } from "react";

type UiMessage = {
  id: string;
  role: "assistant" | "user";
  body: string;
};

type HealthState = {
  status: "checking" | "ready" | "error";
  detail: string;
};

const initialMessages: UiMessage[] = [
  {
    id: "assistant-welcome",
    role: "assistant",
    body:
      "The Local Demo shell is live. Ticket 01 proves the Web Client, BFF, and Agent Backend can see each other before we add streamed chat."
  }
];

export function ChatShell() {
  const [messages, setMessages] = useState(initialMessages);
  const [draft, setDraft] = useState("");
  const [health, setHealth] = useState<HealthState>({
    status: "checking",
    detail: "Checking whether the Agent Backend is reachable through the BFF."
  });

  useEffect(() => {
    let cancelled = false;

    async function loadHealth() {
      try {
        const response = await fetch("/api/agent-health", {
          cache: "no-store"
        });
        const payload = (await response.json()) as {
          reachable: boolean;
          error?: string;
          backend?: { status?: string };
        };

        if (cancelled) {
          return;
        }

        if (!response.ok || !payload.reachable) {
          setHealth({
            status: "error",
            detail:
              payload.error ??
              "The BFF could not confirm the Agent Backend health check."
          });
          return;
        }

        setHealth({
          status: "ready",
          detail: `BFF confirmed the Agent Backend health check with status "${payload.backend?.status ?? "ok"}".`
        });
      } catch (error) {
        if (cancelled) {
          return;
        }

        setHealth({
          status: "error",
          detail:
            error instanceof Error
              ? error.message
              : "The BFF health probe failed unexpectedly."
        });
      }
    }

    loadHealth();

    return () => {
      cancelled = true;
    };
  }, []);

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmed = draft.trim();
    if (!trimmed) {
      return;
    }

    setMessages((current) => [
      ...current,
      {
        id: `user-${current.length + 1}`,
        role: "user",
        body: trimmed
      }
    ]);
    setDraft("");
  }

  const statusClassName = {
    checking: "status-pill status-pill--checking",
    ready: "status-pill status-pill--ready",
    error: "status-pill status-pill--error"
  }[health.status];

  const statusLabel = {
    checking: "Checking backend",
    ready: "Backend reachable",
    error: "Backend unavailable"
  }[health.status];

  return (
    <main className="shell">
      <div className="shell__frame">
        <header className="shell__header">
          <div>
            <p className="shell__eyebrow">Ticket 01 / Local Demo</p>
            <h1 className="shell__title">Chat shell before the first Streamed Turn.</h1>
            <p className="shell__subtitle">
              This screen establishes the browser-side shape of the IM experience
              while the BFF verifies that the Agent Backend is alive and ready for
              ticket 02.
            </p>
          </div>

          <aside className="status-card" aria-live="polite">
            <p className="status-card__label">Agent Backend status</p>
            <div className={statusClassName}>{statusLabel}</div>
            <p className="status-card__detail">{health.detail}</p>
          </aside>
        </header>

        <section className="chat-panel" aria-label="Chat shell">
          <div className="chat-thread">
            {messages.map((message) => (
              <article
                key={message.id}
                className={`message message--${message.role}`}
              >
                <p className="message__meta">
                  {message.role === "assistant" ? "Assistant" : "You"}
                </p>
                <p className="message__body">{message.body}</p>
              </article>
            ))}
          </div>

          <form className="composer" onSubmit={handleSubmit}>
            <label className="composer__label" htmlFor="draft-message">
              Draft the first chat turn
            </label>
            <div className="composer__row">
              <input
                id="draft-message"
                className="composer__input"
                name="draft"
                placeholder="Ask anything. Ticket 02 will stream the reply."
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
              />
              <button className="composer__button" type="submit">
                Add to shell
              </button>
            </div>
            <p className="composer__note">
              This ticket only shapes the IM shell locally. The real Streamed Turn
              lands in ticket 02.
            </p>
          </form>
        </section>
      </div>
    </main>
  );
}

"use client";

import { useChat } from "@ai-sdk/react";
import { DefaultChatTransport, type UIMessage } from "ai";
import { useEffect, useState } from "react";

type HealthState = {
  status: "checking" | "ready" | "error";
  detail: string;
};

const initialMessages: UIMessage[] = [
  {
    id: "assistant-welcome",
    role: "assistant",
    parts: [
      {
        type: "text",
        text:
          "The Local Demo shell is live. Send a message to stream a real Azure OpenAI Agent reply through the BFF."
      }
    ]
  }
];

export function ChatShell() {
  const [draft, setDraft] = useState("");
  const [health, setHealth] = useState<HealthState>({
    status: "checking",
    detail: "Checking whether the Agent Backend is reachable through the BFF."
  });
  const { error, messages, sendMessage, status } = useChat({
    messages: initialMessages,
    transport: new DefaultChatTransport({
      api: "/api/chat"
    })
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
    if (!trimmed || health.status !== "ready" || status !== "ready") {
      return;
    }

    sendMessage({ text: trimmed });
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
  const isStreaming = status === "submitted" || status === "streaming";
  const hasVisibleIssue = health.status === "error" || Boolean(error);

  return (
    <main className="shell">
      <div className="shell__frame">
        <header className="shell__header">
          <div>
            <p className="shell__eyebrow">Ticket 04 / Local Demo Hardening</p>
            <h1 className="shell__title">A real Streamed Turn now crosses every layer.</h1>
            <p className="shell__subtitle">
              Send a message and the Web Client will push an Ephemeral
              Conversation through the BFF, which adapts the Agent Stream into
              the AI SDK chat transport.
            </p>
          </div>

          <aside className="status-card" aria-live="polite">
            <p className="status-card__label">Agent Backend status</p>
            <div className={statusClassName}>{statusLabel}</div>
            <p className="status-card__detail">{health.detail}</p>
          </aside>
        </header>

        <section className="chat-panel" aria-label="Chat shell">
          {hasVisibleIssue ? (
            <div className="status-card status-card--error" role="alert">
              <p className="status-card__label">Local Demo issue</p>
              <div className="status-pill status-pill--error">
                {health.status === "error" ? "Backend unavailable" : "Stream failed"}
              </div>
              <p className="status-card__detail">
                {health.status === "error"
                  ? health.detail
                  : `The Streamed Turn failed. ${error?.message ?? "The Agent Stream failed unexpectedly."}`}
              </p>
            </div>
          ) : null}

          <div className="chat-thread">
            {messages.map((message) => (
              <article
                key={message.id}
                className={`message message--${message.role}`}
              >
                <p className="message__meta">
                  {message.role === "assistant" ? "Assistant" : "You"}
                </p>
                <p className="message__body">
                  {message.parts.map((part, index) =>
                    part.type === "text" ? (
                      <span key={`${message.id}-${index}`}>{part.text}</span>
                    ) : null
                  )}
                </p>
              </article>
            ))}
          </div>

          <form className="composer" onSubmit={handleSubmit}>
            <label className="composer__label" htmlFor="draft-message">
              Send a real Agent turn through the chain
            </label>
            <div className="composer__row">
              <input
                id="draft-message"
                className="composer__input"
                name="draft"
                placeholder="Ask anything. The Agent Backend will stream a real Azure OpenAI reply."
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
                disabled={health.status !== "ready" || status !== "ready"}
              />
              <button
                className="composer__button"
                type="submit"
                disabled={health.status !== "ready" || status !== "ready"}
              >
                {isStreaming ? "Streaming..." : "Send"}
              </button>
            </div>
            <p className="composer__note">
              {isStreaming
                ? "The assistant reply is streaming from the Agent Backend right now."
                : "This turn uses the live Azure OpenAI-backed Agent path through the BFF."}
            </p>
            {error ? (
              <p className="composer__note" role="alert">
                The Streamed Turn failed. {error.message}
              </p>
            ) : null}
          </form>
        </section>
      </div>
    </main>
  );
}

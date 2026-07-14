import { afterEach, describe, expect, it, vi } from "vitest";
import { GET } from "./route";

describe("GET /api/agent-health", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("returns a reachable status when the Agent Backend health endpoint succeeds", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            status: "ok",
            service: "agent-backend",
            checked_at: "2026-07-14T00:00:00Z"
          }),
          {
            status: 200,
            headers: {
              "Content-Type": "application/json"
            }
          }
        )
      )
    );

    const response = await GET();
    const body = await response.json();

    expect(response.status).toBe(200);
    expect(body.reachable).toBe(true);
    expect(body.backend.status).toBe("ok");
  });

  it("returns an unavailable status when the Agent Backend cannot be reached", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new Error("connect ECONNREFUSED 127.0.0.1:8000"))
    );

    const response = await GET();
    const body = await response.json();

    expect(response.status).toBe(503);
    expect(body.reachable).toBe(false);
    expect(body.error).toContain("ECONNREFUSED");
  });
});

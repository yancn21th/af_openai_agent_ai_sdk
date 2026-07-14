import { getAgentBackendUrl } from "../../../lib/agent-backend";

type BackendHealth = {
  status: string;
  service: string;
  checked_at: string;
};

export async function GET() {
  const backendUrl = getAgentBackendUrl();

  try {
    const response = await fetch(`${backendUrl}/health`, {
      cache: "no-store"
    });

    if (!response.ok) {
      return Response.json(
        {
          reachable: false,
          error: `Agent Backend responded with ${response.status}.`,
          backendUrl
        },
        { status: 502 }
      );
    }

    const backend = (await response.json()) as BackendHealth;

    return Response.json(
      {
        reachable: true,
        backendUrl,
        backend
      },
      {
        status: 200,
        headers: {
          "Cache-Control": "no-store"
        }
      }
    );
  } catch (error) {
    return Response.json(
      {
        reachable: false,
        error:
          error instanceof Error
            ? error.message
            : "The BFF could not reach the Agent Backend.",
        backendUrl
      },
      { status: 503 }
    );
  }
}

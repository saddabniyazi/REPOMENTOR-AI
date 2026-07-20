import type {
  ChatMessage,
  ChatSession,
  ChatStreamEvent,
  QuickAction,
  Repository,
  RepositoryFile,
} from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      /* response body wasn't JSON — fall back to statusText */
    }
    throw new ApiError(detail, res.status);
  }
  return res.json() as Promise<T>;
}

export const api = {
  /** Upload a repository ZIP file and run the ingestion pipeline. */
  async uploadRepository(file: File): Promise<Repository> {
    const formData = new FormData();
    formData.append("file", file);
    const res = await fetch(`${API_URL}/api/upload`, {
      method: "POST",
      body: formData,
    });
    return handleResponse<Repository>(res);
  },

  async listRepositories(): Promise<Repository[]> {
    const res = await fetch(`${API_URL}/api/repos`, { cache: "no-store" });
    return handleResponse<Repository[]>(res);
  },

  async getRepository(id: string): Promise<Repository> {
    const res = await fetch(`${API_URL}/api/repos/${id}`, { cache: "no-store" });
    return handleResponse<Repository>(res);
  },

  async getRepositoryFiles(id: string): Promise<RepositoryFile[]> {
    const res = await fetch(`${API_URL}/api/repos/${id}/files`, { cache: "no-store" });
    return handleResponse<RepositoryFile[]>(res);
  },

  async deleteRepository(id: string): Promise<void> {
    const res = await fetch(`${API_URL}/api/repos/${id}`, { method: "DELETE" });
    await handleResponse(res);
  },

  async getQuickActions(): Promise<QuickAction[]> {
    const res = await fetch(`${API_URL}/api/repos/quick-actions`, { cache: "no-store" });
    return handleResponse<QuickAction[]>(res);
  },

  async createChatSession(repositoryId: string, title?: string): Promise<ChatSession> {
    const res = await fetch(`${API_URL}/api/chat/sessions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ repository_id: repositoryId, title }),
    });
    return handleResponse<ChatSession>(res);
  },

  async getMessages(sessionId: string): Promise<ChatMessage[]> {
    const res = await fetch(`${API_URL}/api/chat/sessions/${sessionId}/messages`, {
      cache: "no-store",
    });
    return handleResponse<ChatMessage[]>(res);
  },

  /**
   * Streams a chat answer via Server-Sent Events, invoking `onEvent` for
   * each parsed event. Returns a function to abort the stream early.
   */
  async streamQuery(
    sessionId: string,
    question: string,
    onEvent: (event: ChatStreamEvent) => void,
    onError: (message: string) => void
  ): Promise<() => void> {
    const controller = new AbortController();

    (async () => {
      try {
        const res = await fetch(`${API_URL}/api/chat/query`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: sessionId, question }),
          signal: controller.signal,
        });

        if (!res.ok || !res.body) {
          const body = await res.json().catch(() => ({}));
          onError(body.detail || "Failed to reach RepoMentor AI backend.");
          return;
        }

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });

          // SSE frames are separated by a blank line; each frame may have
          // multiple "field: value" lines — we only care about "data:".
          const frames = buffer.split("\n\n");
          buffer = frames.pop() || "";

          for (const frame of frames) {
            const dataLine = frame.split("\n").find((l) => l.startsWith("data:"));
            if (!dataLine) continue;
            const raw = dataLine.replace(/^data:\s*/, "");
            try {
              const parsed = JSON.parse(raw) as ChatStreamEvent;
              onEvent(parsed);
            } catch {
              /* ignore malformed frame */
            }
          }
        }
      } catch (err) {
        if ((err as Error).name !== "AbortError") {
          onError((err as Error).message || "Connection to backend lost.");
        }
      }
    })();

    return () => controller.abort();
  },
};

export { ApiError };

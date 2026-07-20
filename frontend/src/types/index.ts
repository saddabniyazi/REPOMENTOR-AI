export type RepositoryStatus = "processing" | "ready" | "failed";

export interface Repository {
  id: string;
  name: string;
  status: RepositoryStatus;
  error_message?: string | null;
  file_count: number;
  chunk_count: number;
  created_at: string;
}

export interface RepositoryFile {
  relative_path: string;
  extension: string | null;
  size_bytes: number;
  chunk_count: number;
}

export interface ChatSession {
  id: string;
  repository_id: string;
  title: string;
  created_at: string;
}

export type MessageRole = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  sources?: string[] | null;
  created_at: string;
}

export interface QuickAction {
  id: string;
  label: string;
  prompt: string;
}

/** SSE event payloads emitted by /api/chat/query */
export type ChatStreamEvent =
  | { type: "sources"; sources: string[] }
  | { type: "token"; content: string }
  | { type: "done" }
  | { type: "error"; message: string };

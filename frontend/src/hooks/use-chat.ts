"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import type { ChatMessage, ChatStreamEvent } from "@/types";

/**
 * Owns chat session lifecycle for a given repository:
 * - creates a session on mount
 * - loads prior message history
 * - sends new questions and streams the assistant's answer token-by-token
 */
export function useChat(repositoryId: string) {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .createChatSession(repositoryId)
      .then(async (session) => {
        if (cancelled) return;
        setSessionId(session.id);
        const history = await api.getMessages(session.id);
        if (!cancelled) setMessages(history);
      })
      .catch((err) => setError(err.message || "Failed to start chat session."));

    return () => {
      cancelled = true;
      abortRef.current?.();
    };
  }, [repositoryId]);

  const sendMessage = useCallback(
    async (question: string) => {
      if (!sessionId || isStreaming) return;
      setError(null);

      const userMessage: ChatMessage = {
        id: `local-${Date.now()}`,
        role: "user",
        content: question,
        created_at: new Date().toISOString(),
      };
      const assistantMessage: ChatMessage = {
        id: `local-assistant-${Date.now()}`,
        role: "assistant",
        content: "",
        sources: [],
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, userMessage, assistantMessage]);
      setIsStreaming(true);

      const onEvent = (event: ChatStreamEvent) => {
        if (event.type === "sources") {
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantMessage.id ? { ...m, sources: event.sources } : m))
          );
        } else if (event.type === "token") {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantMessage.id ? { ...m, content: m.content + event.content } : m
            )
          );
        } else if (event.type === "done") {
          setIsStreaming(false);
        } else if (event.type === "error") {
          setError(event.message);
          setIsStreaming(false);
        }
      };

      const onError = (message: string) => {
        setError(message);
        setIsStreaming(false);
      };

      abortRef.current = await api.streamQuery(sessionId, question, onEvent, onError);
    },
    [sessionId, isStreaming]
  );

  return { sessionId, messages, isStreaming, error, sendMessage };
}

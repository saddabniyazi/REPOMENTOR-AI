"use client";

import { useEffect, useRef, useState } from "react";
import { AlertTriangle, Bot } from "lucide-react";
import { MessageBubble } from "@/components/chat/message-bubble";
import { QuickActions } from "@/components/chat/quick-actions";
import { ChatInput } from "@/components/chat/chat-input";
import { useChat } from "@/hooks/use-chat";
import { api } from "@/lib/api";
import type { QuickAction } from "@/types";

export function ChatPanel({ repositoryId }: { repositoryId: string }) {
  const { messages, isStreaming, error, sendMessage } = useChat(repositoryId);
  const [quickActions, setQuickActions] = useState<QuickAction[]>([]);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api.getQuickActions().then(setQuickActions).catch(() => setQuickActions([]));
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const lastMessage = messages[messages.length - 1];

  return (
    <div className="flex h-full flex-col">
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-6 sm:px-8">
        {messages.length === 0 ? (
          <div className="mx-auto flex h-full max-w-lg flex-col items-center justify-center text-center">
            <div className="mb-4 rounded-full bg-primary/10 p-4">
              <Bot className="h-8 w-8 text-primary" />
            </div>
            <h2 className="text-lg font-semibold">Ask RepoMentor AI anything</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Your repository is indexed and ready. Try one of the prompts below or type your own question.
            </p>
            <div className="mt-5">
              <QuickActions actions={quickActions} onSelect={sendMessage} disabled={isStreaming} />
            </div>
          </div>
        ) : (
          <div className="mx-auto flex max-w-3xl flex-col gap-6">
            {messages.map((message) => (
              <MessageBubble
                key={message.id}
                message={message}
                isStreaming={isStreaming && message.id === lastMessage?.id && message.role === "assistant"}
              />
            ))}
          </div>
        )}
      </div>

      <div className="border-t border-border bg-background/80 px-4 py-4 backdrop-blur sm:px-8">
        <div className="mx-auto max-w-3xl space-y-3">
          {error && (
            <div className="flex items-center gap-2 rounded-md border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-red-400">
              <AlertTriangle className="h-4 w-4 shrink-0" />
              {error}
            </div>
          )}
          {messages.length > 0 && (
            <QuickActions actions={quickActions} onSelect={sendMessage} disabled={isStreaming} />
          )}
          <ChatInput onSend={sendMessage} isLoading={isStreaming} />
        </div>
      </div>
    </div>
  );
}

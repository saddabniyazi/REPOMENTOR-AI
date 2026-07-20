"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Loader2, XCircle } from "lucide-react";
import { RepoHeader } from "@/components/chat/repo-header";
import { FileExplorer } from "@/components/chat/file-explorer";
import { ChatPanel } from "@/components/chat/chat-panel";
import { api, ApiError } from "@/lib/api";
import type { Repository } from "@/types";

export default function RepoChatPage() {
  const params = useParams<{ id: string }>();
  const repositoryId = params.id;

  const [repository, setRepository] = useState<Repository | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;

    const poll = async () => {
      try {
        const repo = await api.getRepository(repositoryId);
        if (cancelled) return;
        setRepository(repo);
        // Keep polling while ingestion is still running (e.g. page was
        // opened directly, bypassing the upload-flow redirect).
        if (repo.status === "processing") {
          timer = setTimeout(poll, 2000);
        }
      } catch (err) {
        if (!cancelled) setError(err instanceof ApiError ? err.message : "Failed to load repository.");
      }
    };

    poll();
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [repositoryId]);

  if (error) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-3 text-center">
        <XCircle className="h-10 w-10 text-destructive" />
        <p className="text-muted-foreground">{error}</p>
      </main>
    );
  }

  if (!repository) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-3">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
        <p className="text-sm text-muted-foreground">Loading repository…</p>
      </main>
    );
  }

  if (repository.status === "processing") {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-3 text-center">
        <Loader2 className="h-10 w-10 animate-spin text-primary" />
        <p className="font-medium">Indexing {repository.name}…</p>
        <p className="max-w-sm text-sm text-muted-foreground">
          Extracting files, generating embeddings, and storing them in ChromaDB. This page will
          update automatically.
        </p>
      </main>
    );
  }

  if (repository.status === "failed") {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-3 text-center">
        <XCircle className="h-10 w-10 text-destructive" />
        <p className="font-medium">Ingestion failed</p>
        <p className="max-w-sm text-sm text-muted-foreground">{repository.error_message}</p>
      </main>
    );
  }

  return (
    <main className="flex h-screen flex-col">
      <RepoHeader repository={repository} />
      <div className="flex flex-1 overflow-hidden">
        <aside className="hidden w-64 shrink-0 border-r border-border md:block">
          <FileExplorer repositoryId={repository.id} />
        </aside>
        <div className="flex-1 overflow-hidden">
          <ChatPanel repositoryId={repository.id} />
        </div>
      </div>
    </main>
  );
}

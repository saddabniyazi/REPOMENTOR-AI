"use client";

import { useEffect, useState } from "react";
import { FileCode, FolderTree } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { formatBytes } from "@/lib/utils";
import type { RepositoryFile } from "@/types";

export function FileExplorer({ repositoryId }: { repositoryId: string }) {
  const [files, setFiles] = useState<RepositoryFile[] | null>(null);

  useEffect(() => {
    api
      .getRepositoryFiles(repositoryId)
      .then(setFiles)
      .catch(() => setFiles([]));
  }, [repositoryId]);

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-2 border-b border-border px-4 py-3">
        <FolderTree className="h-4 w-4 text-primary" />
        <h2 className="text-sm font-semibold">Indexed Files</h2>
      </div>
      <div className="flex-1 overflow-y-auto px-2 py-2">
        {files === null ? (
          <div className="space-y-2 px-2">
            {[...Array(8)].map((_, i) => (
              <Skeleton key={i} className="h-5 w-full" />
            ))}
          </div>
        ) : files.length === 0 ? (
          <p className="px-3 py-2 text-xs text-muted-foreground">No files indexed yet.</p>
        ) : (
          <ul className="space-y-0.5">
            {files.map((file) => (
              <li
                key={file.relative_path}
                title={`${file.relative_path} · ${formatBytes(file.size_bytes)} · ${file.chunk_count} chunks`}
                className="flex items-center gap-2 rounded-md px-2 py-1.5 text-xs text-muted-foreground hover:bg-muted/60 hover:text-foreground"
              >
                <FileCode className="h-3.5 w-3.5 shrink-0 text-primary/70" />
                <span className="truncate font-mono">{file.relative_path}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

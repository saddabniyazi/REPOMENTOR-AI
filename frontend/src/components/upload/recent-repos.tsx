"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { FolderGit2, FileCode2 } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { timeAgo } from "@/lib/utils";
import type { Repository } from "@/types";

const STATUS_VARIANT: Record<Repository["status"], "success" | "warning" | "destructive"> = {
  ready: "success",
  processing: "warning",
  failed: "destructive",
};

export function RecentRepos() {
  const [repos, setRepos] = useState<Repository[] | null>(null);

  useEffect(() => {
    api
      .listRepositories()
      .then(setRepos)
      .catch(() => setRepos([]));
  }, []);

  if (repos === null) {
    return (
      <div className="grid w-full max-w-3xl grid-cols-1 gap-3 sm:grid-cols-2">
        {[...Array(2)].map((_, i) => (
          <Skeleton key={i} className="h-20 w-full" />
        ))}
      </div>
    );
  }

  if (repos.length === 0) return null;

  return (
    <div className="w-full max-w-3xl">
      <h2 className="mb-3 text-sm font-medium text-muted-foreground">Recent repositories</h2>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {repos.slice(0, 6).map((repo) => (
          <Link key={repo.id} href={`/repo/${repo.id}`}>
            <Card className="h-full transition-colors hover:border-primary/50">
              <CardContent className="flex items-start gap-3 p-4">
                <div className="mt-0.5 rounded-md bg-primary/10 p-2">
                  <FolderGit2 className="h-4 w-4 text-primary" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <p className="truncate text-sm font-medium">{repo.name}</p>
                    <Badge variant={STATUS_VARIANT[repo.status]} className="shrink-0">
                      {repo.status}
                    </Badge>
                  </div>
                  <p className="mt-1 flex items-center gap-1 text-xs text-muted-foreground">
                    <FileCode2 className="h-3 w-3" />
                    {repo.file_count} files · {repo.chunk_count} chunks · {timeAgo(repo.created_at)}
                  </p>
                </div>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </div>
  );
}

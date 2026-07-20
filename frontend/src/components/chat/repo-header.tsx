"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, Trash2, FolderGit2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import type { Repository } from "@/types";

const STATUS_VARIANT: Record<Repository["status"], "success" | "warning" | "destructive"> = {
  ready: "success",
  processing: "warning",
  failed: "destructive",
};

export function RepoHeader({ repository }: { repository: Repository }) {
  const router = useRouter();

  const handleDelete = async () => {
    if (!confirm(`Delete "${repository.name}" and all its indexed data? This can't be undone.`)) return;
    await api.deleteRepository(repository.id);
    router.push("/");
  };

  return (
    <header className="flex items-center justify-between border-b border-border px-4 py-3 sm:px-6">
      <div className="flex items-center gap-3">
        <Link href="/">
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-4 w-4" />
          </Button>
        </Link>
        <div className="flex items-center gap-2">
          <FolderGit2 className="h-4 w-4 text-primary" />
          <h1 className="text-sm font-semibold sm:text-base">{repository.name}</h1>
          <Badge variant={STATUS_VARIANT[repository.status]}>{repository.status}</Badge>
        </div>
      </div>
      <Button variant="ghost" size="icon" onClick={handleDelete} title="Delete repository">
        <Trash2 className="h-4 w-4 text-muted-foreground hover:text-destructive" />
      </Button>
    </header>
  );
}

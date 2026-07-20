"use client";

import { useCallback, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { UploadCloud, Loader2, FileArchive, AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { api, ApiError } from "@/lib/api";

/**
 * Drag-and-drop / click-to-browse ZIP uploader.
 * On success, redirects the user straight into the chat view for the
 * newly ingested repository.
 */
export function RepoDropzone() {
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [fileName, setFileName] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFile = useCallback(
    async (file: File) => {
      setError(null);

      if (!file.name.toLowerCase().endsWith(".zip")) {
        setError("Please upload a .zip archive of your repository.");
        return;
      }

      setFileName(file.name);
      setIsUploading(true);
      try {
        const repo = await api.uploadRepository(file);
        router.push(`/repo/${repo.id}`);
      } catch (err) {
        const message = err instanceof ApiError ? err.message : "Upload failed. Is the backend running?";
        setError(message);
        setIsUploading(false);
      }
    },
    [router]
  );

  const onDrop = useCallback(
    (e: React.DragEvent<HTMLDivElement>) => {
      e.preventDefault();
      setIsDragging(false);
      const file = e.dataTransfer.files?.[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  return (
    <div className="w-full max-w-xl">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={onDrop}
        onClick={() => !isUploading && inputRef.current?.click()}
        className={`group relative flex cursor-pointer flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed p-12 text-center transition-colors ${
          isDragging
            ? "border-primary bg-primary/5"
            : "border-border hover:border-primary/60 hover:bg-muted/30"
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".zip"
          className="hidden"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleFile(file);
          }}
        />

        {isUploading ? (
          <>
            <Loader2 className="h-10 w-10 animate-spin text-primary" />
            <div>
              <p className="font-medium">Ingesting {fileName}</p>
              <p className="text-sm text-muted-foreground">
                Extracting, chunking, and generating embeddings — this can take a minute for larger repos.
              </p>
            </div>
          </>
        ) : (
          <>
            <div className="rounded-full bg-primary/10 p-3">
              <UploadCloud className="h-8 w-8 text-primary" />
            </div>
            <div>
              <p className="font-medium">Drop your repository .zip here</p>
              <p className="text-sm text-muted-foreground">or click to browse from your computer</p>
            </div>
            <Button type="button" variant="outline" size="sm" className="mt-1">
              <FileArchive className="h-4 w-4" />
              Choose ZIP file
            </Button>
          </>
        )}
      </div>

      {error && (
        <div className="mt-3 flex items-center gap-2 rounded-md border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm text-red-400">
          <AlertTriangle className="h-4 w-4 shrink-0" />
          {error}
        </div>
      )}
    </div>
  );
}

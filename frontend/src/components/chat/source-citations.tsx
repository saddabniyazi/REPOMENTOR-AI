import { FileCode } from "lucide-react";

export function SourceCitations({ sources }: { sources: string[] }) {
  if (!sources || sources.length === 0) return null;

  return (
    <div className="mt-3 flex flex-wrap items-center gap-1.5 border-t border-border/60 pt-3">
      <span className="mr-1 text-xs font-medium text-muted-foreground">Sources:</span>
      {sources.map((src) => (
        <span
          key={src}
          className="inline-flex items-center gap-1 rounded-md border border-border bg-muted/60 px-2 py-0.5 font-mono text-xs text-muted-foreground"
          title={src}
        >
          <FileCode className="h-3 w-3" />
          {src}
        </span>
      ))}
    </div>
  );
}

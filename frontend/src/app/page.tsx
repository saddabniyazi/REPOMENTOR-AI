import { Bot, Zap, ShieldCheck, GitBranch } from "lucide-react";
import { RepoDropzone } from "@/components/upload/repo-dropzone";
import { RecentRepos } from "@/components/upload/recent-repos";

const FEATURES = [
  { icon: Bot, title: "RAG-powered chat", desc: "Ask natural-language questions about any codebase." },
  { icon: Zap, title: "Streaming answers", desc: "Responses stream token-by-token, just like ChatGPT." },
  { icon: GitBranch, title: "Cited sources", desc: "Every answer shows exactly which files it came from." },
  { icon: ShieldCheck, title: "Private by default", desc: "Each repo gets its own isolated vector collection." },
];

export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center px-4 py-16 sm:py-24">
      <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-border bg-muted/40 px-3 py-1 text-xs text-muted-foreground">
        <Bot className="h-3.5 w-3.5 text-primary" />
        AI-powered codebase assistant
      </div>

      <h1 className="max-w-2xl text-center text-4xl font-bold tracking-tight sm:text-5xl">
        Chat with your <span className="text-primary">codebase</span>
      </h1>
      <p className="mt-4 max-w-xl text-center text-muted-foreground">
        Upload a GitHub repository and RepoMentor AI will index it with Retrieval-Augmented
        Generation so you can ask questions, find bugs, and generate docs — grounded in your
        actual code.
      </p>

      <div className="mt-10 flex w-full flex-col items-center gap-6">
        <RepoDropzone />
        <RecentRepos />
      </div>

      <div className="mt-20 grid w-full max-w-4xl grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {FEATURES.map(({ icon: Icon, title, desc }) => (
          <div key={title} className="rounded-lg border border-border bg-card p-4">
            <Icon className="mb-2 h-5 w-5 text-primary" />
            <h3 className="text-sm font-semibold">{title}</h3>
            <p className="mt-1 text-xs text-muted-foreground">{desc}</p>
          </div>
        ))}
      </div>
    </main>
  );
}

import { Bot, User } from "lucide-react";
import { cn } from "@/lib/utils";
import type { MessageRole } from "@/types";

export function RoleAvatar({ role }: { role: MessageRole }) {
  const isUser = role === "user";
  return (
    <div
      className={cn(
        "flex h-8 w-8 shrink-0 items-center justify-center rounded-full",
        isUser ? "bg-accent/15 text-accent" : "bg-primary/15 text-primary"
      )}
    >
      {isUser ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
    </div>
  );
}

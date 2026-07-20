import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RepoMentor AI — Chat with your codebase",
  description:
    "Upload a GitHub repository and chat with your codebase using Retrieval-Augmented Generation.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}

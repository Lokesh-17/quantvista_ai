import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "QuantVista AI — Indian Equity Research",
  description: "AI-assisted equity research and decision-support platform.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen font-mono">{children}</body>
    </html>
  );
}

import type { Metadata } from "next";
import { Source_Serif_4, Inter, IBM_Plex_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const serif = Source_Serif_4({
  subsets: ["latin"],
  variable: "--font-serif",
  weight: ["500", "600", "700"],
});
const sans = Inter({ subsets: ["latin"], variable: "--font-sans" });
const mono = IBM_Plex_Mono({ subsets: ["latin"], variable: "--font-mono", weight: ["400", "500"] });

export const metadata: Metadata = {
  title: "ScholarLens — AI Research Assistant",
  description: "Upload papers. Get structured summaries, citation-backed answers, and side-by-side comparisons.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${serif.variable} ${sans.variable} ${mono.variable}`}>
      <body className="font-sans min-h-screen flex flex-col">
        <header className="border-b border-border bg-paper/90 backdrop-blur sticky top-0 z-30">
          <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
            <Link href="/" className="flex items-center gap-2 group">
              <span className="w-7 h-7 rounded-sm bg-indigo flex items-center justify-center text-paper font-serif text-sm font-semibold">
                S
              </span>
              <span className="font-serif text-lg font-semibold tracking-tight text-ink">
                ScholarLens
              </span>
            </Link>
            <nav className="flex items-center gap-6 text-sm">
              <Link href="/" className="text-muted hover:text-ink transition-colors focus-ring rounded-sm px-1">
                Library
              </Link>
              <Link href="/compare" className="text-muted hover:text-ink transition-colors focus-ring rounded-sm px-1">
                Compare
              </Link>
            </nav>
          </div>
        </header>
        <main className="flex-1">{children}</main>
        <footer className="border-t border-border">
          <div className="max-w-6xl mx-auto px-6 py-6 text-xs text-muted font-mono">
            ScholarLens — structured extraction · citation-grounded Q&amp;A · paper comparison
          </div>
        </footer>
      </body>
    </html>
  );
}

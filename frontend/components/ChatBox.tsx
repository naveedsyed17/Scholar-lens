"use client";

import { useState } from "react";
import { askQuestion, Citation } from "@/lib/api";
import CitationChip from "./CitationChip";

interface QAItem {
  question: string;
  answer: string;
  citations: Citation[];
}

export default function ChatBox({ paperId }: { paperId: string }) {
  const [question, setQuestion] = useState("");
  const [items, setItems] = useState<QAItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async () => {
    const q = question.trim();
    if (!q || loading) return;
    setLoading(true);
    setError(null);
    try {
      const res = await askQuestion(paperId, q);
      setItems((prev) => [...prev, { question: q, answer: res.answer, citations: res.citations }]);
      setQuestion("");
    } catch (e: any) {
      setError(e.message || "Something went wrong answering that question.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-md border border-border bg-surface shadow-card flex flex-col h-full">
      <div className="p-4 border-b border-border">
        <h3 className="font-serif text-base font-semibold text-ink">Ask this paper</h3>
        <p className="text-xs text-muted mt-0.5">
          Answers are grounded in the paper text — every claim links back to a page.
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-5 max-h-[520px]">
        {items.length === 0 && (
          <p className="text-sm text-muted italic">
            Try: &ldquo;What dataset did they use?&rdquo; or &ldquo;What are the main limitations?&rdquo;
          </p>
        )}
        {items.map((item, i) => (
          <div key={i} className="space-y-2">
            <p className="text-sm font-medium text-ink">{item.question}</p>
            <p className="text-sm text-ink/90 leading-relaxed bg-paper rounded-md p-3 border border-border">
              {item.answer}
            </p>
            {item.citations.length > 0 && (
              <div className="flex flex-wrap gap-1.5 pt-0.5">
                {item.citations.map((c, ci) => (
                  <CitationChip key={ci} citation={c} index={ci} />
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && <p className="text-sm text-muted font-mono">Thinking…</p>}
        {error && <p className="text-sm text-red-600">{error}</p>}
      </div>

      <div className="p-3 border-t border-border flex gap-2">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit()}
          placeholder="Ask a question about this paper…"
          className="flex-1 rounded-md border border-border bg-paper px-3 py-2 text-sm text-ink
            focus:outline-none focus:ring-1 focus:ring-indigo focus:border-indigo"
        />
        <button
          onClick={submit}
          disabled={loading || !question.trim()}
          className="rounded-md bg-indigo text-paper px-4 py-2 text-sm font-medium hover:bg-indigo-light
            disabled:opacity-40 disabled:cursor-not-allowed transition-colors focus-ring"
        >
          Ask
        </button>
      </div>
    </div>
  );
}

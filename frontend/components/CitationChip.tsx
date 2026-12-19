"use client";

import { useState } from "react";
import { Citation } from "@/lib/api";

export default function CitationChip({ citation, index }: { citation: Citation; index: number }) {
  const [open, setOpen] = useState(false);

  return (
    <span className="relative inline-block">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        onBlur={() => setTimeout(() => setOpen(false), 150)}
        className="inline-flex items-center gap-1 align-middle rounded-sm border border-amber/40 bg-amber-light
          px-1.5 py-0.5 text-[11px] font-mono font-medium text-amber hover:bg-amber/20 transition-colors focus-ring"
      >
        p.{citation.page_num}
      </button>
      {open && (
        <span className="absolute z-20 left-0 top-full mt-1.5 w-64 rounded-md border border-border bg-surface
          shadow-card p-3 text-xs text-ink leading-relaxed font-sans">
          <span className="block text-[10px] font-mono uppercase tracking-wide text-muted mb-1">
            Page {citation.page_num} excerpt
          </span>
          &ldquo;{citation.snippet}&rdquo;
        </span>
      )}
    </span>
  );
}

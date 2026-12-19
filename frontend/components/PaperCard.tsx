"use client";

import Link from "next/link";
import { Paper } from "@/lib/api";
import StatusBadge from "./StatusBadge";

export default function PaperCard({
  paper,
  selectable,
  selected,
  onToggleSelect,
}: {
  paper: Paper;
  selectable?: boolean;
  selected?: boolean;
  onToggleSelect?: (id: string) => void;
}) {
  const content = (
    <div
      className={`group rounded-md border bg-surface p-5 shadow-card transition-all
        ${selected ? "border-indigo ring-1 ring-indigo" : "border-border hover:border-indigo/40"}`}
    >
      <div className="flex items-start justify-between gap-3 mb-3">
        <span className="font-mono text-[11px] text-muted">
          {paper.page_count ? `${paper.page_count}p` : "—"}
        </span>
        <StatusBadge status={paper.status} />
      </div>
      <h3 className="font-serif text-base font-semibold text-ink leading-snug line-clamp-3 mb-2">
        {paper.title || paper.filename}
      </h3>
      <p className="text-xs text-muted font-mono truncate">{paper.filename}</p>
      {paper.status === "failed" && paper.error_message && (
        <p className="mt-2 text-xs text-red-600">{paper.error_message}</p>
      )}
    </div>
  );

  if (selectable) {
    return (
      <button
        type="button"
        onClick={() => onToggleSelect?.(paper.id)}
        disabled={paper.status !== "ready"}
        className="text-left w-full disabled:opacity-50 disabled:cursor-not-allowed focus-ring rounded-md"
      >
        {content}
      </button>
    );
  }

  return (
    <Link href={`/papers/${paper.id}`} className="focus-ring rounded-md block">
      {content}
    </Link>
  );
}

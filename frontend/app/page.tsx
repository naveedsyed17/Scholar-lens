"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { listPapers, Paper } from "@/lib/api";
import UploadDropzone from "@/components/UploadDropzone";
import PaperCard from "@/components/PaperCard";

export default function LibraryPage() {
  const [papers, setPapers] = useState<Paper[] | null>(null);
  const pollRef = useRef<NodeJS.Timeout | null>(null);

  const refresh = useCallback(async () => {
    try {
      const data = await listPapers();
      setPapers(data);
    } catch {
      setPapers([]);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  // Poll while any paper is still processing, so status/extraction updates live.
  useEffect(() => {
    const hasProcessing = papers?.some((p) => p.status === "processing");
    if (hasProcessing) {
      pollRef.current = setInterval(refresh, 3000);
    }
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, [papers, refresh]);

  return (
    <div className="max-w-6xl mx-auto px-6 py-12">
      <div className="mb-10 max-w-2xl">
        <h1 className="font-serif text-3xl font-semibold text-ink mb-3">
          Your research library
        </h1>
        <p className="text-muted leading-relaxed">
          Upload a paper to get a structured breakdown — problem, methodology, dataset,
          model, results, limitations, and future work — plus citation-backed answers
          to any question you ask about it.
        </p>
      </div>

      <div className="mb-12 max-w-xl">
        <UploadDropzone onUploaded={refresh} />
      </div>

      {papers === null ? (
        <p className="text-muted text-sm font-mono">Loading library…</p>
      ) : papers.length === 0 ? (
        <div className="rounded-md border border-dashed border-border p-10 text-center text-muted">
          No papers yet. Upload your first PDF above to get started.
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {papers.map((p) => (
            <PaperCard key={p.id} paper={p} />
          ))}
        </div>
      )}
    </div>
  );
}

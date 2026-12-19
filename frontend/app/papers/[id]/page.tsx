"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { getPaper, deletePaper, PaperDetail } from "@/lib/api";
import StatusBadge from "@/components/StatusBadge";
import ExtractionPanel from "@/components/ExtractionPanel";
import ChatBox from "@/components/ChatBox";

export default function PaperDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const [paper, setPaper] = useState<PaperDetail | null>(null);
  const [notFound, setNotFound] = useState(false);
  const pollRef = useRef<NodeJS.Timeout | null>(null);

  const refresh = useCallback(async () => {
    try {
      const data = await getPaper(params.id);
      setPaper(data);
    } catch {
      setNotFound(true);
    }
  }, [params.id]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  useEffect(() => {
    if (paper?.status === "processing") {
      pollRef.current = setInterval(refresh, 3000);
    }
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, [paper?.status, refresh]);

  const handleDelete = async () => {
    if (!confirm("Delete this paper and all its data?")) return;
    await deletePaper(params.id);
    router.push("/");
  };

  if (notFound) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-16 text-center text-muted">
        Paper not found. <Link href="/" className="text-indigo underline">Back to library</Link>
      </div>
    );
  }

  if (!paper) {
    return <div className="max-w-6xl mx-auto px-6 py-16 text-muted font-mono text-sm">Loading…</div>;
  }

  return (
    <div className="max-w-6xl mx-auto px-6 py-10">
      <div className="flex items-start justify-between gap-4 mb-8">
        <div>
          <Link href="/" className="text-xs text-muted hover:text-ink font-mono">
            ← Library
          </Link>
          <h1 className="font-serif text-2xl font-semibold text-ink mt-2 mb-2 max-w-2xl">
            {paper.title || paper.filename}
          </h1>
          <div className="flex items-center gap-3">
            <StatusBadge status={paper.status} />
            <span className="text-xs text-muted font-mono">
              {paper.page_count ? `${paper.page_count} pages` : ""}
            </span>
          </div>
        </div>
        <button
          onClick={handleDelete}
          className="text-xs text-muted hover:text-red-600 font-mono border border-border rounded-md px-3 py-1.5 hover:border-red-300 transition-colors"
        >
          Delete
        </button>
      </div>

      {paper.status === "processing" && (
        <div className="rounded-md border border-amber/30 bg-amber-light p-5 text-sm text-amber">
          Still processing this paper — parsing, embedding, and extracting structured info.
          This usually takes under a minute. This page will update automatically.
        </div>
      )}

      {paper.status === "failed" && (
        <div className="rounded-md border border-red-200 bg-red-50 p-5 text-sm text-red-700">
          {paper.error_message || "Something went wrong processing this paper."}
        </div>
      )}

      {paper.status === "ready" && paper.extraction && (
        <div className="grid grid-cols-1 lg:grid-cols-[1.1fr_0.9fr] gap-8 items-start">
          <ExtractionPanel extraction={paper.extraction} />
          <ChatBox paperId={paper.id} />
        </div>
      )}
    </div>
  );
}

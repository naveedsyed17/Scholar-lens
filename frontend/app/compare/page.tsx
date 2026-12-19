"use client";

import { useEffect, useState } from "react";
import { listPapers, compareResults, Paper, CompareResponse } from "@/lib/api";
import PaperCard from "@/components/PaperCard";
import ComparisonTable from "@/components/ComparisonTable";

export default function ComparePage() {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [result, setResult] = useState<CompareResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listPapers().then(setPapers).catch(() => setPapers([]));
  }, []);

  const toggle = (id: string) => {
    setSelected((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id);
      if (prev.length >= 4) return prev;
      return [...prev, id];
    });
    setResult(null);
  };

  const runCompare = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await compareResults(selected);
      setResult(res);
    } catch (e: any) {
      setError(e.message || "Comparison failed.");
    } finally {
      setLoading(false);
    }
  };

  const readyPapers = papers.filter((p) => p.status === "ready");

  return (
    <div className="max-w-6xl mx-auto px-6 py-12">
      <div className="mb-8 max-w-2xl">
        <h1 className="font-serif text-3xl font-semibold text-ink mb-3">Compare papers</h1>
        <p className="text-muted leading-relaxed">
          Pick 2–4 papers from your library. ScholarLens compares their structured
          extractions field by field and summarizes the key differences.
        </p>
      </div>

      {readyPapers.length < 2 ? (
        <div className="rounded-md border border-dashed border-border p-10 text-center text-muted">
          You need at least 2 fully-processed papers to compare. Upload more from the library.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5 mb-6">
            {readyPapers.map((p) => (
              <PaperCard
                key={p.id}
                paper={p}
                selectable
                selected={selected.includes(p.id)}
                onToggleSelect={toggle}
              />
            ))}
          </div>

          <div className="flex items-center gap-4 mb-10">
            <button
              onClick={runCompare}
              disabled={selected.length < 2 || loading}
              className="rounded-md bg-indigo text-paper px-5 py-2.5 text-sm font-medium hover:bg-indigo-light
                disabled:opacity-40 disabled:cursor-not-allowed transition-colors focus-ring"
            >
              {loading ? "Comparing…" : `Compare ${selected.length || ""} papers`}
            </button>
            <span className="text-xs text-muted font-mono">
              {selected.length}/4 selected (min 2)
            </span>
          </div>

          {error && <p className="text-sm text-red-600 mb-6">{error}</p>}

          {result && <ComparisonTable result={result} />}
        </>
      )}
    </div>
  );
}

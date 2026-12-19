import { Extraction } from "@/lib/api";

const ROWS: { key: keyof Extraction; label: string }[] = [
  { key: "problem", label: "Problem" },
  { key: "methodology", label: "Methodology" },
  { key: "dataset", label: "Dataset" },
  { key: "model", label: "Model" },
  { key: "results", label: "Results" },
  { key: "limitations", label: "Limitations" },
  { key: "future_work", label: "Future work" },
];

export default function ExtractionPanel({ extraction }: { extraction: Extraction }) {
  return (
    <div className="rounded-md border border-border bg-surface shadow-card overflow-hidden">
      {extraction.summary && (
        <div className="p-5 border-b border-border bg-indigo/[0.03]">
          <div className="text-[11px] font-mono uppercase tracking-wide text-indigo mb-1.5">
            Summary
          </div>
          <p className="text-sm text-ink leading-relaxed">{extraction.summary}</p>
        </div>
      )}
      <dl className="divide-y divide-border">
        {ROWS.map(({ key, label }) => (
          <div key={key} className="p-5 grid grid-cols-1 sm:grid-cols-[140px_1fr] gap-1.5 sm:gap-4">
            <dt className="text-[11px] font-mono uppercase tracking-wide text-muted pt-0.5">
              {label}
            </dt>
            <dd className="text-sm text-ink leading-relaxed">
              {extraction[key] || "Not specified"}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

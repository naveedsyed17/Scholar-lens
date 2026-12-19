import { CompareResponse } from "@/lib/api";

const FIELD_LABELS: Record<string, string> = {
  problem: "Problem",
  methodology: "Methodology",
  dataset: "Dataset",
  model: "Model",
  results: "Results",
  limitations: "Limitations",
  future_work: "Future work",
};

export default function ComparisonTable({ result }: { result: CompareResponse }) {
  return (
    <div className="space-y-8">
      <div className="rounded-md border border-indigo/20 bg-indigo/[0.04] p-5">
        <div className="text-[11px] font-mono uppercase tracking-wide text-indigo mb-1.5">
          Analysis
        </div>
        <p className="text-sm text-ink leading-relaxed">{result.narrative}</p>
      </div>

      <div className="overflow-x-auto rounded-md border border-border bg-surface shadow-card">
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="border-b border-border bg-paper">
              <th className="text-left p-4 font-mono text-[11px] uppercase tracking-wide text-muted w-36">
                Field
              </th>
              {result.papers.map((p) => (
                <th key={p.id} className="text-left p-4 font-serif font-semibold text-ink min-w-[220px]">
                  {p.title || p.filename}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {result.field_comparison.map((row) => (
              <tr key={row.field} className="border-b border-border last:border-0">
                <td className="p-4 font-mono text-[11px] uppercase tracking-wide text-muted align-top">
                  {FIELD_LABELS[row.field] || row.field}
                </td>
                {result.papers.map((p) => (
                  <td key={p.id} className="p-4 text-ink leading-relaxed align-top">
                    {row.values[p.id] || "—"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

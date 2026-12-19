import { PaperStatus } from "@/lib/api";

const STYLES: Record<PaperStatus, string> = {
  processing: "bg-amber-light text-amber border border-amber/30",
  ready: "bg-sage/10 text-sage border border-sage/30",
  failed: "bg-red-50 text-red-700 border border-red-200",
};

const LABELS: Record<PaperStatus, string> = {
  processing: "Processing",
  ready: "Ready",
  failed: "Failed",
};

export default function StatusBadge({ status }: { status: PaperStatus }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-sm text-xs font-mono font-medium ${STYLES[status]}`}
    >
      {status === "processing" && (
        <span className="w-1.5 h-1.5 rounded-full bg-amber animate-pulse" />
      )}
      {LABELS[status]}
    </span>
  );
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type PaperStatus = "processing" | "ready" | "failed";

export interface Paper {
  id: string;
  filename: string;
  title: string | null;
  status: PaperStatus;
  error_message: string | null;
  page_count: string | null;
  uploaded_at: string;
}

export interface Extraction {
  summary: string | null;
  problem: string | null;
  methodology: string | null;
  dataset: string | null;
  model: string | null;
  results: string | null;
  limitations: string | null;
  future_work: string | null;
}

export interface PaperDetail extends Paper {
  extraction: Extraction | null;
}

export interface Citation {
  page_num: number;
  snippet: string;
}

export interface AskResponse {
  answer: string;
  citations: Citation[];
}

export interface ComparisonField {
  field: string;
  values: Record<string, string>;
}

export interface CompareResponse {
  papers: Paper[];
  field_comparison: ComparisonField[];
  narrative: string;
}

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // ignore
    }
    throw new Error(detail);
  }
  return res.json();
}

export async function listPapers(): Promise<Paper[]> {
  const res = await fetch(`${API_URL}/api/papers`, { cache: "no-store" });
  return handle(res);
}

export async function getPaper(id: string): Promise<PaperDetail> {
  const res = await fetch(`${API_URL}/api/papers/${id}`, { cache: "no-store" });
  return handle(res);
}

export async function uploadPaper(file: File): Promise<Paper> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_URL}/api/papers/upload`, { method: "POST", body: form });
  return handle(res);
}

export async function deletePaper(id: string): Promise<void> {
  const res = await fetch(`${API_URL}/api/papers/${id}`, { method: "DELETE" });
  await handle(res);
}

export async function askQuestion(paperId: string, question: string): Promise<AskResponse> {
  const res = await fetch(`${API_URL}/api/qa/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ paper_id: paperId, question }),
  });
  return handle(res);
}

export async function compareResults(paperIds: string[]): Promise<CompareResponse> {
  const res = await fetch(`${API_URL}/api/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ paper_ids: paperIds }),
  });
  return handle(res);
}

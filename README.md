# ScholarLens — AI Research Assistant

Upload research papers, get a structured breakdown (problem, methodology,
dataset, model, results, limitations, future work), ask citation-backed
questions, and compare multiple papers side by side.

Not a generic "chat with PDF" app — the two features that make it more than
that are:
- **Structured extraction** stored as real data (not just chat text)
- **Multi-paper comparison** — a field-by-field diff across papers' extracted data
- **Citation-grounded Q&A** — every answer links back to the exact page it came from

## Stack

| Layer      | Tech |
|------------|------|
| Frontend   | Next.js 14 (App Router) + TypeScript + Tailwind CSS |
| Backend    | Python + FastAPI |
| Database   | PostgreSQL + pgvector |
| LLM        | Groq API (extraction, Q&A, comparison) |
| Embeddings | `sentence-transformers` (local, free, no API key) |
| Infra      | Docker Compose |

No Kubernetes, no microservices, no message queues — one backend service, one
frontend service, one database.

---

## How to run (Docker — recommended, works the same on Windows/Mac/Linux)

**Prerequisites:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running, and a free Groq API key from https://console.groq.com/keys.

1. Copy the environment file and add your API key:

   **Windows (PowerShell):**
   ```powershell
   copy .env.example .env
   notepad .env
   ```

   **Mac/Linux:**
   ```bash
   cp .env.example .env
   nano .env
   ```

   Fill in `GROQ_API_KEY=gsk-...`. Leave everything else as-is.

2. From the project root, build and start everything:
   ```bash
   docker compose up --build
   ```
   First run takes a few minutes (downloads Postgres/pgvector image, installs
   Python and Node dependencies, downloads the small local embedding model).

3. Open the app:
   - Frontend: http://localhost:3000
   - Backend API docs (Swagger): http://localhost:8000/docs

4. Upload a PDF from `sample_data/` (or your own paper) and try it out.

5. Stop everything:
   ```bash
   docker compose down
   ```
   (Add `-v` to also wipe the database volume and start fresh next time.)

That's it — Docker Compose creates the Postgres database, enables the
`pgvector` extension, and creates all tables automatically on backend
startup. No manual migration step needed.

---

## How to run locally without Docker (Windows)

Useful if you want to `pip install` / debug things directly, or Docker isn't available.

**Prerequisites:** Python 3.11+, Node.js 20+, and PostgreSQL 16 with the
[pgvector extension](https://github.com/pgvector/pgvector#installation) installed.

### 1. Database
Create the database (adjust to your local Postgres setup):
```powershell
psql -U postgres -c "CREATE USER scholarlens WITH PASSWORD 'scholarlens';"
psql -U postgres -c "CREATE DATABASE scholarlens OWNER scholarlens;"
```
Tables + the `vector` extension are created automatically when the backend starts.

### 2. Backend
```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example ..\.env
:: edit ..\.env — set GROQ_API_KEY, and set DATABASE_URL to:
:: postgresql+psycopg://scholarlens:scholarlens@localhost:5432/scholarlens
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend (in a second terminal)
```powershell
cd frontend
npm install
set NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```
Open http://localhost:3000.

---

## Sample data

`sample_data/` contains two short, generated "research paper" PDFs
(`sample_paper_A_tinysent.pdf`, `sample_paper_B_sentgraph.pdf`) about a
shared topic (sentiment classification) with different methods, datasets,
and results — upload both to try the comparison feature immediately.

---

## Project structure

```
scholarlens/
├── docker-compose.yml
├── .env.example
├── sample_data/                # sample PDFs for demoing
├── scripts/
│   └── make_sample_pdfs.py     # regenerates the sample PDFs
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI app entrypoint
│   │   ├── config.py           # settings from env vars
│   │   ├── db.py                # SQLAlchemy engine/session, init_db()
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── models/              # SQLAlchemy models (paper, chunk, extraction)
│   │   ├── routers/             # papers (upload/list/get), qa (ask), compare
│   │   └── services/
│   │       ├── pdf_parser.py    # PDF -> per-page text
│   │       ├── chunker.py       # per-page text -> overlapping chunks
│   │       ├── embeddings.py    # local sentence-transformers embeddings
│   │       ├── llm_client.py    # thin Groq API wrapper
│   │       ├── extraction.py    # structured 7-field extraction
│   │       ├── rag.py           # retrieval + citation-backed Q&A
│   │       └── comparison.py    # multi-paper structured comparison
│   ├── requirements.txt
│   └── Dockerfile
└── frontend/
    ├── app/
    │   ├── page.tsx              # library (upload + list)
    │   ├── papers/[id]/page.tsx  # paper detail (extraction + Q&A)
    │   └── compare/page.tsx      # comparison view
    ├── components/                # UploadDropzone, PaperCard, ExtractionPanel,
    │                               # ChatBox, CitationChip, ComparisonTable, StatusBadge
    ├── lib/api.ts                 # typed fetch wrappers to the backend
    └── Dockerfile
```

## How each feature works

- **Upload & ingest**: PDF is saved, then processed in a background task —
  text extracted page-by-page (`pdfplumber`), split into overlapping,
  page-aware chunks, embedded locally, and stored in Postgres with pgvector.
- **Structured extraction**: one LLM call over the paper's text returns a
  fixed JSON schema (problem/methodology/dataset/model/results/limitations/future_work),
  saved as real columns in the `extractions` table.
- **Citation-backed Q&A**: your question is embedded, the top-k most similar
  chunks for that paper are retrieved via pgvector cosine distance, and the
  LLM is asked to answer using only those chunks and say which ones it used
  — the page numbers of those chunks become the citations shown in the UI.
- **Compare papers**: pulls the already-extracted structured fields for 2–4
  papers (not raw text) and asks the LLM for a field-by-field comparison
  table plus a short narrative — fast and consistent because it reuses
  extraction data instead of re-reading full papers.

## Troubleshooting

- **"Failed to fetch font" during `npm run build`** — this only happens if
  the machine building the frontend has no internet access (Next.js fetches
  Google Fonts at build time). Docker builds and normal local machines have
  internet access, so this resolves itself.
- **A paper stays "Processing" for a long time / fails** — check backend logs
  (`docker compose logs backend`). Common causes: missing/invalid
  `GROQ_API_KEY`, or a scanned/image-only PDF with no extractable text.
- **First upload is slow** — the local embedding model (~80MB) downloads once
  on first use and is cached after that.

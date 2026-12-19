"""
Retrieval-augmented Q&A: embed the question, pull the top-k most
similar chunks (scoped to one paper) via pgvector cosine distance,
then ask the LLM to answer using only those chunks and to reference
which of them it used, so we can map the answer back to page numbers.
"""
import uuid
from typing import List

from sqlalchemy.orm import Session

from app.config import settings
from app.models.chunk import Chunk
from app.services.embeddings import embed_text
from app.services.llm_client import complete_json

SYSTEM_PROMPT = """You are a research assistant answering questions about a specific
academic paper using ONLY the provided excerpts. If the excerpts don't
contain the answer, say so honestly instead of guessing.
Always respond with ONLY a valid JSON object, no markdown fences, no commentary."""


def retrieve_top_chunks(db: Session, paper_id: uuid.UUID, question: str, k: int = None) -> List[Chunk]:
    k = k or settings.TOP_K_CHUNKS
    query_vec = embed_text(question)
    results = (
        db.query(Chunk)
        .filter(Chunk.paper_id == paper_id)
        .order_by(Chunk.embedding.cosine_distance(query_vec))
        .limit(k)
        .all()
    )
    return results


def answer_question(db: Session, paper_id: uuid.UUID, question: str) -> dict:
    chunks = retrieve_top_chunks(db, paper_id, question)

    if not chunks:
        return {"answer": "This paper hasn't finished processing yet, or has no readable text.", "citations": []}

    excerpt_block = "\n\n".join(
        f"[Excerpt {i+1} | Page {c.page_num}]\n{c.text}" for i, c in enumerate(chunks)
    )

    user_prompt = f"""Answer the question below using ONLY the excerpts provided.

Respond as a JSON object with exactly these keys:
- "answer": your answer in 2-6 sentences, grounded in the excerpts
- "used_excerpts": a list of excerpt numbers (integers, e.g. [1, 3]) that you actually used to answer

QUESTION: {question}

EXCERPTS:
{excerpt_block}
"""
    result = complete_json(SYSTEM_PROMPT, user_prompt, max_tokens=800)

    used_indices = result.get("used_excerpts", [])
    citations = []
    for idx in used_indices:
        i = idx - 1
        if 0 <= i < len(chunks):
            c = chunks[i]
            snippet = c.text[:220] + ("..." if len(c.text) > 220 else "")
            citations.append({"page_num": c.page_num, "snippet": snippet})

    # Fallback: if the model didn't cite anything specific, cite the top chunk
    if not citations and chunks:
        c = chunks[0]
        citations.append({"page_num": c.page_num, "snippet": c.text[:220]})

    return {"answer": result.get("answer", ""), "citations": citations}

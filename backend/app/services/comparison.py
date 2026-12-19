"""
Compares 2+ papers using their already-extracted structured fields
(not raw text) - this is what keeps comparison fast, cheap, and
consistent, and is the piece that makes this more than "chat with two
PDFs at once".
"""
from typing import List

from app.models.extraction import Extraction
from app.models.paper import Paper
from app.services.llm_client import complete_json
from app.services.extraction import FIELDS

SYSTEM_PROMPT = """You are a research analyst comparing multiple academic papers based
on their extracted structured summaries. Be specific and point out concrete
differences and similarities, not generic statements.
Always respond with ONLY a valid JSON object, no markdown fences, no commentary."""


def compare_papers(papers: List[Paper], extractions: List[Extraction]) -> dict:
    papers_block = ""
    for p, e in zip(papers, extractions):
        papers_block += f"\n\n=== Paper: {p.title or p.filename} (id: {p.id}) ===\n"
        for field in FIELDS:
            value = getattr(e, field, None) or "Not specified"
            papers_block += f"{field}: {value}\n"

    user_prompt = f"""Compare the following papers field by field.

Respond as a JSON object with exactly these keys:
- "narrative": a 4-8 sentence narrative summary of the key similarities and
  differences across all papers (mention specifics: datasets, methods, results)
- "field_comparison": a list of objects, one per field in
  {FIELDS}, each shaped like:
  {{"field": "<field name>", "values": {{"<paper_id>": "<short 1-2 sentence comparison-relevant value>", ...}}}}

PAPERS:
{papers_block}
"""
    result = complete_json(SYSTEM_PROMPT, user_prompt, max_tokens=2500)
    result.setdefault("narrative", "")
    result.setdefault("field_comparison", [])
    return result

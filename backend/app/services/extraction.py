"""
Runs a single LLM call over a paper's full text to pull out the
structured 7-field schema plus a short summary. Kept as one
deterministic call (no agent loop) because the task is a fixed-shape
extraction, not an open-ended workflow.
"""
from typing import List, Tuple

from app.services.llm_client import complete_json

SYSTEM_PROMPT = """You are an expert research paper analyst. You read academic
papers and extract structured information precisely and concisely.
Always respond with ONLY a valid JSON object, no markdown fences, no commentary."""

FIELDS = ["problem", "methodology", "dataset", "model", "results", "limitations", "future_work"]

# Cap how much raw paper text we send in one extraction call, to keep
# cost/latency predictable. Papers are usually front-loaded with the
# most important info (abstract, intro, methods) so truncating the tail
# is an acceptable MVP trade-off.
MAX_CHARS_FOR_EXTRACTION = 18000


def extract_structured_info(pages: List[Tuple[int, str]]) -> dict:
    full_text = "\n\n".join(f"[Page {p}]\n{t}" for p, t in pages)
    if len(full_text) > MAX_CHARS_FOR_EXTRACTION:
        full_text = full_text[:MAX_CHARS_FOR_EXTRACTION]

    user_prompt = f"""Read the research paper text below and extract the following
as a JSON object with EXACTLY these keys:

- "summary": a concise 3-5 sentence plain-language summary of the paper
- "problem": what problem/question the paper addresses
- "methodology": the approach/method used
- "dataset": the dataset(s) used, or "Not specified" if none
- "model": the model/architecture used, or "Not specified" if none
- "results": the key results/findings, with numbers if available
- "limitations": limitations the authors mention, or "Not explicitly stated"
- "future_work": future work the authors mention, or "Not explicitly stated"

Keep each value to 2-4 sentences. Be specific and factual, don't invent numbers.

PAPER TEXT:
{full_text}
"""
    data = complete_json(SYSTEM_PROMPT, user_prompt, max_tokens=1200)

    # Ensure every expected key exists even if the model skipped one
    for field in FIELDS:
        data.setdefault(field, "Not specified")
    data.setdefault("summary", "")
    return data

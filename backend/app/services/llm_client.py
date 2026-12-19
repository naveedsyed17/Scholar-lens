"""
Thin wrapper around the Groq API (OpenAI-compatible chat completions)
so the rest of the app never touches the SDK directly. Centralizing
this makes it easy to swap models or providers later.
"""
import json
import re

from groq import Groq

from app.config import settings

_client = Groq(api_key=settings.GROQ_API_KEY)


def complete(system: str, user: str, max_tokens: int = 1500) -> str:
    """Single-turn completion. Returns the raw text response."""
    response = _client.chat.completions.create(
        model=settings.GROQ_MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return (response.choices[0].message.content or "").strip()


def complete_json(system: str, user: str, max_tokens: int = 1500) -> dict:
    """
    Same as complete(), but expects (and parses) a JSON object back.
    Strips markdown code fences if the model adds them anyway.
    """
    raw = complete(system, user, max_tokens=max_tokens)
    cleaned = re.sub(r"^```(json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: try to find the first {...} block
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise

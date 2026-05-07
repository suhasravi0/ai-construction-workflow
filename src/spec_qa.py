"""
Spec Q&A
--------
Answers natural-language questions about a specification document.
Cites paragraph references for every claim. Useful for field staff
who need fast answers without reading 40 pages of spec.
"""
from anthropic import Anthropic

from .prompts import SPEC_QA_SYSTEM_PROMPT


def ask_spec(spec_text: str, question: str, model: str = "claude-sonnet-4-5") -> str:
    """Answer a question about a spec section. Returns formatted answer text."""
    client = Anthropic()
    user_message = f"SPECIFICATION:\n{spec_text}\n\nQUESTION:\n{question}"
    response = client.messages.create(
        model=model,
        max_tokens=800,
        system=SPEC_QA_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    return response.content[0].text.strip()

from collections import defaultdict
from google import genai
from app.config import settings

_HISTORY: dict[str, list[dict[str, str]]] = defaultdict(list)
MAX_TURNS = 6


def _get_client() -> genai.Client:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")
    return genai.Client(api_key=settings.gemini_api_key)


def get_history(conversation_id: str) -> list[dict[str, str]]:
    return _HISTORY[conversation_id][-MAX_TURNS:]


def append_history(conversation_id: str, question: str, answer: str) -> None:
    _HISTORY[conversation_id].append({"role": "user", "content": question})
    _HISTORY[conversation_id].append({"role": "assistant", "content": answer})
    _HISTORY[conversation_id] = _HISTORY[conversation_id][-MAX_TURNS:]


def reset_history(conversation_id: str) -> None:
    _HISTORY.pop(conversation_id, None)


def rewrite_followup_question(question: str, history: list[dict[str, str]]) -> str:
    if not history:
        return question
    client = _get_client()
    transcript = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in history)
    prompt = (
        "Rewrite the latest customer question into a standalone FinBase banking question "
        "using the conversation history only to resolve pronouns or omissions. "
        "Do not add facts. Return only the rewritten question.\n\n"
        f"History:\n{transcript}\n\nLatest Question: {question}"
    )
    resp = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
    )
    rewritten = (resp.text or "").strip()
    return rewritten or question


def generate_grounded_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return (
            "I couldn't find supporting information for that question in the provided "
            "FinBase knowledge base. Please contact FinBase customer support for clarification."
        )

    client = _get_client()
    context_blocks = []
    for i, c in enumerate(chunks, start=1):
        m = c["metadata"]
        context_blocks.append(
            f"[{i}] Source: {m['source']} | Page: {m['page']} | Section: {m.get('section', 'N/A')}\n{c['text']}"
        )

    prompt = (
        "You are FinBase's customer support assistant.\n"
        "Answer the customer's question using ONLY the provided financial knowledge-base context.\n"
        "Rules:\n"
        "1. Never invent rates, fees, tenures, slabs, or policies.\n"
        "2. If the context does not answer the question, explicitly state it is unavailable.\n"
        "3. Preserve exact figures, GST terms, and conditions.\n"
        "4. Cite the source document, section, and page inline where relevant.\n\n"
        f"Retrieved Context:\n" + "\n\n".join(context_blocks) + "\n\n"
        f"Customer Question:\n{question}"
    )
    resp = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
    )
    return (resp.text or "").strip()
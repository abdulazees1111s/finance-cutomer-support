from fastapi import APIRouter, HTTPException
from app.schemas.chat_schema import ChatRequest, ChatResponse, SourceReference
from app.services.llm_service import (
    append_history,
    generate_grounded_answer,
    get_history,
    reset_history,
    rewrite_followup_question,
)
from app.services.retriever import retrieve_chunks

router = APIRouter(prefix="/api", tags=["chat"])

REFUSAL_ANSWER = (
    "I couldn't find supporting information for that question in the provided "
    "FinBase knowledge base. Please contact FinBase customer support for clarification."
)
REFUSAL_MARKERS = (
    "unavailable",
    "not in the provided",
    "couldn't find supporting information",
    "no information",
    "do not have information",
)


def _is_refusal(answer: str, chunks: list[dict]) -> bool:
    if not chunks:
        return True
    normalized = answer.strip().lower()
    return any(marker in normalized for marker in REFUSAL_MARKERS)


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        history = get_history(payload.conversation_id)
        standalone_q = rewrite_followup_question(question, history) if history else question
        chunks = retrieve_chunks(standalone_q)

        if not chunks:
            grounded = False
            answer = REFUSAL_ANSWER
            sources: list[SourceReference] = []
        else:
            answer = generate_grounded_answer(standalone_q, chunks)
            if _is_refusal(answer, chunks):
                grounded = False
                answer = REFUSAL_ANSWER
                sources = []
            else:
                grounded = True
                seen: set[tuple[str, int, str, str]] = set()
                sources = []
                for c in chunks:
                    m = c["metadata"]
                    key = (
                        m["source"],
                        int(m["page"]),
                        m.get("section", "General Policy"),
                        m["category"],
                    )
                    if key not in seen:
                        seen.add(key)
                        sources.append(
                            SourceReference(
                                document=key[0],
                                page=key[1],
                                section=key[2],
                                category=key[3],
                            )
                        )
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"RAG pipeline error: {exc}") from exc

    append_history(payload.conversation_id, standalone_q, answer)
    return ChatResponse(
        answer=answer,
        sources=sources,
        grounded=grounded,
        rewritten_question=standalone_q if standalone_q != question else None,
    )


@router.post("/chat/reset/{conversation_id}")
def reset_chat(conversation_id: str) -> dict:
    reset_history(conversation_id)
    return {"status": "reset", "conversation_id": conversation_id}
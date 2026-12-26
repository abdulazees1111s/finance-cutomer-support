from app.config import settings
from app.services.embeddings import embed_query
from app.services.vector_store import get_collection

CATEGORY_KEYWORDS = {
    "fixed_deposits_wealth": ["fd", "fixed deposit", "senior citizen", "maturity", "tenure"],
    "payments_upi": ["upi", "reversal", "refund", "pin reset", "failed payment", "t+"],
    "credit_cards": ["credit card", "neo", "cashback", "annual fee", "joining fee"],
    "savings_banking": ["savings", "zero balance", "account balance", "slab"],
    "personal_loans": ["personal loan", "foreclosure", "prepayment", "emi", "processing fee"],
    "kyc_security": ["kyc", "video kyc", "fraud", "aadhaar", "pan", "security"],
}


def infer_category(question: str) -> str | None:
    q = question.lower()
    scores = {
        cat: sum(1 for kw in kws if kw in q)
        for cat, kws in CATEGORY_KEYWORDS.items()
    }
    best_cat, best_score = max(scores.items(), key=lambda item: item[1])
    # Avoid forcing a filter on multi-product/comparison queries
    if best_score == 0 or sum(1 for s in scores.values() if s > 0) > 1:
        return None
    return best_cat


def retrieve_chunks(question: str, top_k: int | None = None) -> list[dict]:
    k = top_k or settings.top_k
    collection = get_collection()
    if collection.count() == 0:
        return []

    q_vec = embed_query(question)
    category = infer_category(question)
    where_filter = {"category": category} if category else None

    results = collection.query(
        query_embeddings=[q_vec],
        n_results=k,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]

    filtered: list[dict] = []
    for doc, meta, dist in zip(docs, metas, dists):
        if dist <= settings.max_distance_threshold:
            filtered.append({
                "text": doc,
                "metadata": meta,
                "distance": float(dist),
            })

    # Fallback to unfiltered search if category-filtered query returned nothing
    if not filtered and where_filter:
        results = collection.query(
            query_embeddings=[q_vec],
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )
        for doc, meta, dist in zip(
            results.get("documents", [[]])[0],
            results.get("metadatas", [[]])[0],
            results.get("distances", [[]])[0],
        ):
            if dist <= settings.max_distance_threshold:
                filtered.append({
                    "text": doc,
                    "metadata": meta,
                    "distance": float(dist),
                })

    return filtered
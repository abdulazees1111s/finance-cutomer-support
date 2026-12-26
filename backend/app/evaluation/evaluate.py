import json
from pathlib import Path
from app.services.retriever import retrieve_chunks

EVAL_PATH = Path(__file__).with_name("test_questions.json")


def run_evaluation(k: int = 4) -> dict:
    cases = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    answerable_cases = [c for c in cases if c["answerable"]]
    unanswerable_cases = [c for c in cases if not c["answerable"]]

    precisions, recalls, mrrs = [], [], []
    for case in answerable_cases:
        chunks = retrieve_chunks(case["question"], top_k=k)
        expected_src = case["expected_source"]
        matches = [1 if c["metadata"]["source"] == expected_src else 0 for c in chunks]

        precisions.append(sum(matches) / max(len(chunks), 1))
        recalls.append(1.0 if any(matches) else 0.0)

        rank = next((idx + 1 for idx, m in enumerate(matches) if m == 1), None)
        mrrs.append(1.0 / rank if rank else 0.0)

    refusal_hits = sum(
        1 for c in unanswerable_cases if len(retrieve_chunks(c["question"], top_k=k)) == 0
    )

    metrics = {
        f"precision_at_{k}": round(sum(precisions) / max(len(precisions), 1), 3),
        f"recall_at_{k}": round(sum(recalls) / max(len(recalls), 1), 3),
        "mrr": round(sum(mrrs) / max(len(mrrs), 1), 3),
        "retrieval_refusal_rate": round(refusal_hits / max(len(unanswerable_cases), 1), 3),
    }
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    run_evaluation()
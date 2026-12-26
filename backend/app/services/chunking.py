import hashlib
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_records(
    records: list[dict],
    chunk_size: int = 700,
    chunk_overlap: int = 100,
) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[dict] = []
    for rec in records:
        meta = rec["metadata"]
        splits = splitter.split_text(rec["text"])
        for idx, part in enumerate(splits):
            chunk_text = part.strip()
            if not chunk_text:
                continue
            chunk_meta = {
                "source": meta["source"],
                "page": int(meta["page"]),
                "category": meta["category"],
                "section": meta.get("section", "General Policy"),
                "chunk_index": idx,
            }
            digest = hashlib.sha256(
                f"{chunk_meta['source']}:{chunk_meta['page']}:{idx}:{chunk_text}".encode("utf-8")
            ).hexdigest()[:16]
            chunks.append({
                "id": f"chunk_{digest}",
                "text": chunk_text,
                "metadata": chunk_meta,
            })
    return chunks
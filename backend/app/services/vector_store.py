import hashlib
import json
from pathlib import Path
import chromadb
from app.config import settings
from app.services.chunking import chunk_records
from app.services.document_loader import load_all_pdfs
from app.services.embeddings import embed_texts
from app.services.preprocessing import preprocess_records

COLLECTION_NAME = "finbase_knowledge_base"


def _compute_manifest(data_dir: Path) -> dict[str, str]:
    manifest: dict[str, str] = {}
    for pdf in sorted(data_dir.glob("*.pdf")):
        manifest[pdf.name] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    return manifest


def get_collection() -> chromadb.Collection:
    Path(settings.chroma_dir).mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=settings.chroma_dir)
    return client.get_or_create_collection(name=COLLECTION_NAME)


def ensure_indexed(force_reindex: bool = False) -> dict:
    data_dir = Path(settings.data_dir)
    manifest_path = Path(settings.chroma_dir) / "manifest.json"
    current_manifest = _compute_manifest(data_dir)
    collection = get_collection()

    previous_manifest: dict[str, str] = {}
    if manifest_path.exists():
        previous_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if not force_reindex and current_manifest == previous_manifest and collection.count() > 0:
        return {"status": "skipped", "chunks": collection.count()}

    # Rebuild cleanly when source PDFs change or force_reindex=True
    client = chromadb.PersistentClient(path=settings.chroma_dir)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    raw_records = load_all_pdfs(data_dir)
    cleaned_records = preprocess_records(raw_records)
    chunks = chunk_records(cleaned_records)

    batch_size = 64
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        embeddings = embed_texts([c["text"] for c in batch])
        collection.add(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
            embeddings=embeddings,
        )

    manifest_path.write_text(json.dumps(current_manifest, indent=2), encoding="utf-8")
    return {"status": "indexed", "chunks": len(chunks)}
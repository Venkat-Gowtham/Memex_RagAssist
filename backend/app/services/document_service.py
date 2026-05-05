"""
Document Service — handles file ingestion, chunking, and ChromaDB storage.
Supported formats: PDF, TXT, MD, DOCX
"""
import os
import uuid
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
)
from langchain_chroma import Chroma

from app.config import settings
from app.services.embedding_service import get_embeddings

logger = logging.getLogger(__name__)

# ── Meta store (JSON file to persist doc metadata) ────────────────────────────
META_FILE = Path(settings.CHROMA_DB_PATH) / "doc_meta.json"


def _load_meta() -> Dict:
    if META_FILE.exists():
        with open(META_FILE, "r") as f:
            return json.load(f)
    return {}


def _save_meta(meta: Dict):
    META_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(META_FILE, "w") as f:
        json.dump(meta, f, indent=2, default=str)


# ── Vector Store ───────────────────────────────────────────────────────────────
def get_vector_store() -> Chroma:
    return Chroma(
        collection_name=settings.CHROMA_COLLECTION,
        embedding_function=get_embeddings(),
        persist_directory=settings.CHROMA_DB_PATH,
    )


# ── Loaders ───────────────────────────────────────────────────────────────────
def _load_file(file_path: str, file_type: str):
    ext = file_type.lower()
    if ext == "pdf":
        return PyPDFLoader(file_path).load()
    elif ext in ("txt", "md", "markdown"):
        return TextLoader(file_path, encoding="utf-8").load()
    elif ext in ("docx",):
        return Docx2txtLoader(file_path).load()
    else:
        raise ValueError(f"Unsupported file type: {ext}")


# ── Main ingest function ───────────────────────────────────────────────────────
async def ingest_document(file_path: str, filename: str) -> Dict:
    """Chunk and embed a document into ChromaDB. Returns metadata dict."""
    file_ext = Path(filename).suffix.lstrip(".").lower()
    doc_id = str(uuid.uuid4())

    logger.info(f"Ingesting: {filename} (id={doc_id})")

    # 1. Load raw documents
    raw_docs = _load_file(file_path, file_ext)

    # 2. Recursive chunking
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    chunks = splitter.split_documents(raw_docs)

    # 3. Attach metadata to each chunk
    for i, chunk in enumerate(chunks):
        chunk.metadata.update({
            "doc_id": doc_id,
            "filename": filename,
            "chunk_index": i,
        })

    # 4. Store in ChromaDB
    vs = get_vector_store()
    chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
    vs.add_documents(chunks, ids=chunk_ids)

    # 5. Persist metadata
    file_size = os.path.getsize(file_path)
    meta = _load_meta()
    meta[doc_id] = {
        "id": doc_id,
        "filename": filename,
        "file_type": file_ext,
        "size_bytes": file_size,
        "chunk_count": len(chunks),
        "uploaded_at": datetime.utcnow().isoformat(),
    }
    _save_meta(meta)

    logger.info(f"Ingested {len(chunks)} chunks for {filename}")
    return meta[doc_id]


def list_documents() -> List[Dict]:
    return list(_load_meta().values())


def delete_document(doc_id: str) -> bool:
    meta = _load_meta()
    if doc_id not in meta:
        return False

    # Remove from ChromaDB by metadata filter
    vs = get_vector_store()
    try:
        vs._collection.delete(where={"doc_id": doc_id})
    except Exception as e:
        logger.warning(f"ChromaDB delete error: {e}")

    # Remove from meta
    del meta[doc_id]
    _save_meta(meta)
    return True

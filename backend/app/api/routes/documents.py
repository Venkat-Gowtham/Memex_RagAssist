"""
Documents API — upload, list, delete documents.
"""
import os
import tempfile
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from app.services.document_service import ingest_document, list_documents, delete_document

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {"pdf", "txt", "md", "markdown", "docx"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and ingest a document into the knowledge base."""
    ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Supported: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Save temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp:
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large (max 50MB)")
        tmp.write(content)
        tmp_path = tmp.name

    try:
        meta = await ingest_document(tmp_path, file.filename)
        return {
            "success": True,
            "message": f"Successfully ingested '{file.filename}' ({meta['chunk_count']} chunks)",
            "document": meta,
        }
    except Exception as e:
        logger.error(f"Ingestion error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


@router.get("/")
async def get_documents():
    """List all ingested documents."""
    docs = list_documents()
    return {"documents": docs, "total": len(docs)}


@router.delete("/{doc_id}")
async def remove_document(doc_id: str):
    """Delete a document from the knowledge base."""
    success = delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"success": True, "message": "Document deleted successfully"}

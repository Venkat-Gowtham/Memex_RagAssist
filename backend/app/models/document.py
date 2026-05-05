from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentMeta(BaseModel):
    id: str
    filename: str
    file_type: str
    size_bytes: int
    chunk_count: int
    uploaded_at: datetime
    summary: Optional[str] = None


class DocumentResponse(BaseModel):
    success: bool
    message: str
    document: Optional[DocumentMeta] = None


class DocumentListResponse(BaseModel):
    documents: list[DocumentMeta]
    total: int

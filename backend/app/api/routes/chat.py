"""
Chat API — streaming-ready chat endpoint using the ReAct agent.
"""
import uuid
import logging
from fastapi import APIRouter, HTTPException

from app.models.chat import ChatRequest, ChatResponse
from app.core.agent import run_agent

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint. The ReAct agent decides whether to:
    - Search the knowledge base (RAG)
    - Summarize documents
    - Extract action items
    - Create todos
    - Search the web
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    session_id = request.session_id or str(uuid.uuid4())

    logger.info(f"Chat [{session_id}]: {request.message[:80]}...")

    history = [{"role": m.role, "content": m.content} for m in request.history]

    result = await run_agent(request.message, history)

    return ChatResponse(
        answer=result["answer"],
        sources=result["sources"],
        tool_calls=result["tool_calls"],
        session_id=session_id,
    )


@router.get("/health")
async def health():
    return {"status": "ok", "service": "chat"}

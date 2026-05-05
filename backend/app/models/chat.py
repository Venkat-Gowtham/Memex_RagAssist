from pydantic import BaseModel
from typing import Optional, List


class ChatMessage(BaseModel):
    role: str          # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []
    session_id: str = "default"


class Source(BaseModel):
    filename: str
    chunk: str
    score: float


class ToolCall(BaseModel):
    tool_name: str
    input: dict
    output: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[Source] = []
    tool_calls: List[ToolCall] = []
    session_id: str


class TodoItem(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    priority: str = "medium"    # low | medium | high
    completed: bool = False
    created_at: str


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    completed: Optional[bool] = None

"""
Todos API — CRUD operations for todo items.
"""
import uuid
import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException

from app.models.chat import TodoItem, TodoCreate, TodoUpdate
from app.core.tools import _load_todos, _save_todos

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/todos", tags=["todos"])


@router.get("/")
async def get_todos(status: Optional[str] = "all"):
    todos = _load_todos()
    if status == "pending":
        todos = [t for t in todos if not t["completed"]]
    elif status == "completed":
        todos = [t for t in todos if t["completed"]]
    return {"todos": todos, "total": len(todos)}


@router.post("/", response_model=TodoItem)
async def create_todo(todo: TodoCreate):
    new_todo = {
        "id": str(uuid.uuid4()),
        "title": todo.title,
        "description": todo.description or "",
        "priority": todo.priority,
        "completed": False,
        "created_at": datetime.utcnow().isoformat(),
    }
    todos = _load_todos()
    todos.append(new_todo)
    _save_todos(todos)
    return new_todo


@router.patch("/{todo_id}")
async def update_todo(todo_id: str, update: TodoUpdate):
    todos = _load_todos()
    for todo in todos:
        if todo["id"] == todo_id:
            if update.title is not None:
                todo["title"] = update.title
            if update.description is not None:
                todo["description"] = update.description
            if update.priority is not None:
                todo["priority"] = update.priority
            if update.completed is not None:
                todo["completed"] = update.completed
            _save_todos(todos)
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


@router.delete("/{todo_id}")
async def delete_todo(todo_id: str):
    todos = _load_todos()
    original_len = len(todos)
    todos = [t for t in todos if t["id"] != todo_id]
    if len(todos) == original_len:
        raise HTTPException(status_code=404, detail="Todo not found")
    _save_todos(todos)
    return {"success": True, "message": "Todo deleted"}

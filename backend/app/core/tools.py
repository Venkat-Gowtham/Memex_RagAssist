"""
LangChain Tools — compatible with langchain>=1.0 / langchain-community>=0.3
Tools: rag_search, summarize_doc, extract_action_items, create_todo, list_todos, web_search, create_calendar_event
"""
import json
import re
import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from langchain_core.tools import tool

from app.config import settings
from app.core.rag import retrieve_relevant_chunks, build_rag_context

logger = logging.getLogger(__name__)

# ── Shared todo store (JSON persistence) ──────────────────────────────────────
TODO_FILE = Path(settings.CHROMA_DB_PATH) / "todos.json"


def _load_todos():
    if TODO_FILE.exists():
        with open(TODO_FILE) as f:
            return json.load(f)
    return []


def _save_todos(todos):
    TODO_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TODO_FILE, "w") as f:
        json.dump(todos, f, indent=2)


# ── Tool Definitions ───────────────────────────────────────────────────────────

@tool
def rag_search(query: str) -> str:
    """
    Search the personal knowledge base (uploaded notes, PDFs, documents)
    to find relevant information. Use this when the user asks about their
    own notes, documents, or anything they may have uploaded.
    """
    chunks = retrieve_relevant_chunks(query, k=5)
    if not chunks:
        return "No relevant information found in your knowledge base for this query."
    return build_rag_context(chunks)


@tool
def summarize_document(query: str) -> str:
    """
    Retrieve and summarize a specific document or topic from the knowledge base.
    Input should describe what to summarize (e.g., 'my architecture discussion notes').
    """
    chunks = retrieve_relevant_chunks(query, k=8)
    if not chunks:
        return "Could not find the document in your knowledge base."
    return build_rag_context(chunks)


@tool
def extract_action_items(topic: str) -> str:
    """
    Extract action items, tasks, or TODOs from documents related to the given topic.
    Useful for processing meeting notes, planning documents, etc.
    """
    query = f"action items tasks todos pending {topic}"
    chunks = retrieve_relevant_chunks(query, k=6)
    if not chunks:
        return f"No action items found for '{topic}' in your knowledge base."
    return build_rag_context(chunks)


@tool
def create_todo(title_and_description: str) -> str:
    """
    Create a new todo/task item.
    Input format: 'Title | Description | priority'
    Priority can be: low, medium, high. Description and priority are optional.
    Example: 'Review API design | Check the endpoints discussed in meeting | high'
    """
    parts = [p.strip() for p in title_and_description.split("|")]
    title = parts[0] if parts else title_and_description
    description = parts[1] if len(parts) > 1 else ""
    priority = parts[2].lower() if len(parts) > 2 else "medium"
    if priority not in ("low", "medium", "high"):
        priority = "medium"

    todo = {
        "id": str(uuid.uuid4()),
        "title": title,
        "description": description,
        "priority": priority,
        "completed": False,
        "created_at": datetime.utcnow().isoformat(),
    }
    todos = _load_todos()
    todos.append(todo)
    _save_todos(todos)
    return f"✅ Todo created: '{title}' (priority: {priority})"


@tool
def list_todos(filter_status: str = "all") -> str:
    """
    List all todo items. filter_status can be 'all', 'pending', or 'completed'.
    """
    todos = _load_todos()
    if filter_status == "pending":
        todos = [t for t in todos if not t["completed"]]
    elif filter_status == "completed":
        todos = [t for t in todos if t["completed"]]

    if not todos:
        return "No todos found."

    lines = []
    for t in todos:
        status = "✅" if t["completed"] else "⬜"
        lines.append(f"{status} [{t['priority'].upper()}] {t['title']}")
        if t.get("description"):
            lines.append(f"   → {t['description']}")

    return "\n".join(lines)


@tool
def web_search(query: str) -> str:
    """
    Search the web for the latest information on a topic.
    Only use this when the user explicitly asks for web search or latest information
    that would not be in their personal notes.
    """
    try:
        from langchain_community.tools.tavily_search import TavilySearchResults
        if not settings.TAVILY_API_KEY or settings.TAVILY_API_KEY.startswith("tvly-your"):
            return "Web search is not configured. Add TAVILY_API_KEY to backend/.env (free at https://app.tavily.com)."
        search = TavilySearchResults(
            max_results=3,
            tavily_api_key=settings.TAVILY_API_KEY,
        )
        results = search.invoke(query)
        if not results:
            return "No web results found."
        lines = []
        for r in results:
            lines.append(f"**{r.get('title', 'Result')}**\n{r.get('content', '')}\nURL: {r.get('url', '')}")
        return "\n\n---\n\n".join(lines)
    except Exception as e:
        return f"Web search failed: {str(e)}"


# ── Google Calendar Tool ──────────────────────────────────────────────────────
@tool
def create_calendar_event(event_text: str) -> str:
    """
    Create a Google Calendar event from natural language.
    Use this when the user says things like:
      - "add to calendar: prepare for LP at 6pm today"
      - "schedule a meeting tomorrow at 10am for 1 hour"
      - "remind me to review notes at 5:30pm"

    Input: full natural language event description including title, date, and time.
    Example: "Prepare for Amazon LP interview at 6:00pm today for 1 hour"
    """
    try:
        from app.services.calendar_service import create_google_calendar_event, _parse_event_time

        # Parse time from the natural language
        start_dt, end_dt, duration = _parse_event_time(event_text)

        # Extract title — everything before time keywords
        title = re.sub(
            r'\s*(at|from|@|for|on|today|tomorrow)\s.*$', '',
            event_text, flags=re.IGNORECASE
        ).strip()
        if not title:
            title = event_text[:60]

        created = create_google_calendar_event(
            title=title,
            description=f"Created by MySecondBrain agent\n\nOriginal request: {event_text}",
            start_dt=start_dt,
            end_dt=end_dt,
        )

        event_link = created.get("htmlLink", "")
        start_fmt  = start_dt.strftime("%d %b %Y at %I:%M %p")
        return (
            f"✅ Calendar event created!\n"
            f"📅 **{title}**\n"
            f"🕐 {start_fmt} ({duration} min)\n"
            f"🔗 [Open in Google Calendar]({event_link})"
        )

    except FileNotFoundError as e:
        return (
            f"⚠️ Google Calendar not configured yet.\n\n"
            f"{str(e)}\n\n"
            f"**Quick Setup (5 min):**\n"
            f"1. Go to https://console.cloud.google.com\n"
            f"2. Create project → Enable **Google Calendar API**\n"
            f"3. Credentials → OAuth 2.0 → Desktop App → Download JSON\n"
            f"4. Save as `backend/credentials.json`\n"
            f"5. Ask me again — browser will open for one-time consent"
        )
    except Exception as e:
        logger.error(f"Calendar error: {e}", exc_info=True)
        return f"❌ Failed to create calendar event: {str(e)[:200]}"


# ── Tool registry ──────────────────────────────────────────────────────────────
ALL_TOOLS = [
    rag_search,
    summarize_document,
    extract_action_items,
    create_todo,
    list_todos,
    web_search,
    create_calendar_event,
]

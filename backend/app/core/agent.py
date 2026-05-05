"""
Agent Core — REAL tool calling using ChatGroq.bind_tools()
The LLM decides which tools to call. Python executes them. Results loop back.

Flow:
  User message
       │
       ▼
  LLM (with tools bound) → decides → tool_calls: [{name, args, id}]
       │
       ▼
  Python executes each tool → ToolMessage(result, tool_call_id)
       │
       ▼
  LLM sees results → may call more tools OR generates final answer
       │
       ▼
  Answer with sources + tool call log
"""
import logging
import re
from typing import List, Dict, Any

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
    AIMessage,
)
from langchain_core.tools import BaseTool
from app.config import settings
from app.core.tools import ALL_TOOLS

logger = logging.getLogger(__name__)

# Build a name → tool lookup for fast execution
TOOL_MAP: Dict[str, BaseTool] = {t.name: t for t in ALL_TOOLS}


# ── LLM Factory ───────────────────────────────────────────────────────────────
def _get_llm():
    if settings.LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.LLM_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.2,
        )
    else:
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=settings.LLM_MODEL,
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0.2,
        )


# ── System Prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are MySecondBrain — a personal AI knowledge assistant for a developer.

You have access to tools to help answer questions. Use them intelligently:

- **rag_search**: ALWAYS use this first when the user asks about their notes, documents, or topics they may have uploaded. Search before answering.
- **summarize_document**: Use when user explicitly asks to summarize a document or topic.
- **extract_action_items**: Use when user asks for tasks, todos, or action items from their notes.
- **create_todo**: Use when user wants to create/add a task or todo item.
- **list_todos**: Use when user asks about their pending tasks or todos.
- **web_search**: Use ONLY when user explicitly says "search online", "search web", "search the internet", "latest", or asks for current/recent information.
- **create_calendar_event**: Use when user wants to schedule something on their calendar — phrases like "add to calendar", "schedule", "remind me at", "create an event", or any time they mention a specific time/date for an activity.

## Rules:
- Always search the knowledge base first before answering document-related questions
- Cite which document information comes from
- Be concise and developer-friendly
- Use code examples when relevant
- If RAG returns no results, say so clearly — don't hallucinate
"""


# ── Format conversation history ───────────────────────────────────────────────
def _build_messages(message: str, history: List[Dict]) -> List:
    msgs = [SystemMessage(content=SYSTEM_PROMPT)]
    # Add up to last 6 turns of history
    for h in history[-6:]:
        if h["role"] == "user":
            msgs.append(HumanMessage(content=h["content"]))
        else:
            msgs.append(AIMessage(content=h["content"]))
    msgs.append(HumanMessage(content=message))
    return msgs


# ── Execute a single tool ─────────────────────────────────────────────────────
def _execute_tool(tool_name: str, tool_args: Dict) -> str:
    tool = TOOL_MAP.get(tool_name)
    if not tool:
        return f"Error: Tool '{tool_name}' not found."
    try:
        # LangChain tools accept either a string or a dict
        if isinstance(tool_args, dict) and len(tool_args) == 1:
            result = tool.invoke(list(tool_args.values())[0])
        else:
            result = tool.invoke(tool_args)
        return str(result)
    except Exception as e:
        logger.warning(f"Tool '{tool_name}' failed: {e}")
        return f"Tool error: {str(e)}"


# ── Parse sources from RAG output ─────────────────────────────────────────────
def _extract_sources(observation: str) -> List[Dict]:
    sources = []
    seen = set()
    filenames = re.findall(r'\[Source \d+: ([^\|]+)', observation)
    scores    = re.findall(r'relevance: ([\d.]+)', observation)
    lines     = observation.split("\n")
    snippet   = " ".join(lines[1:4]) if len(lines) > 1 else observation[:200]
    for i, fn in enumerate(filenames):
        fn = fn.strip()
        if fn not in seen:
            seen.add(fn)
            sources.append({
                "filename": fn,
                "chunk":    snippet[:300],
                "score":    float(scores[i]) if i < len(scores) else 0.8,
            })
    return sources


# ── Main agent function ───────────────────────────────────────────────────────
async def run_agent(message: str, history: List[Dict]) -> Dict[str, Any]:
    """
    Real tool-calling agent loop:
    1. LLM sees message + tools → decides what to call
    2. Python executes the chosen tools
    3. Results fed back to LLM as ToolMessage
    4. LLM generates final answer (or calls more tools)
    5. Loop max 6 times to prevent infinite recursion
    """
    tool_calls_log = []
    sources = []

    try:
        llm = _get_llm()
        # ── KEY: bind tools to LLM so it knows what's available ──────────────
        llm_with_tools = llm.bind_tools(ALL_TOOLS)

        messages = _build_messages(message, history)
        max_iterations = 6

        for iteration in range(max_iterations):
            logger.info(f"Agent iteration {iteration + 1}/{max_iterations}")

            # ── LLM call ──────────────────────────────────────────────────────
            response: AIMessage = await llm_with_tools.ainvoke(messages)
            messages.append(response)  # LLM response becomes part of conversation

            # ── Check if LLM wants to call tools ─────────────────────────────
            if not response.tool_calls:
                # LLM is satisfied — return final answer
                logger.info(f"Agent done after {iteration + 1} iteration(s)")
                return {
                    "answer":     response.content or "No answer generated.",
                    "sources":    sources,
                    "tool_calls": tool_calls_log,
                }

            # ── Execute each tool the LLM requested ──────────────────────────
            for tc in response.tool_calls:
                tool_name = tc["name"]
                tool_args = tc["args"]
                tool_id   = tc["id"]

                logger.info(f"Executing tool: {tool_name}({tool_args})")
                result = _execute_tool(tool_name, tool_args)

                # Log for frontend display
                tool_calls_log.append({
                    "tool_name": tool_name,
                    "input":     tool_args,
                    "output":    result[:500],
                })

                # Extract document sources from RAG results
                if "rag_search" in tool_name or "summarize" in tool_name:
                    sources.extend(_extract_sources(result))

                # ── Feed tool result back to LLM ──────────────────────────────
                messages.append(ToolMessage(
                    content=result,
                    tool_call_id=tool_id,
                ))

        # Max iterations hit — return whatever content we have
        logger.warning("Agent hit max iterations")
        last_content = next(
            (m.content for m in reversed(messages) if isinstance(m, AIMessage) and m.content),
            "I reached the maximum number of reasoning steps. Please try a simpler question."
        )
        return {
            "answer":     last_content,
            "sources":    sources,
            "tool_calls": tool_calls_log,
        }

    except Exception as e:
        logger.error(f"Agent error: {e}", exc_info=True)
        err = str(e)
        hint = ""
        if "401" in err or "api_key" in err.lower():
            hint = "\n\n💡 **Fix**: Check your `GROQ_API_KEY` in `backend/.env`"
        elif "decommission" in err.lower():
            hint = "\n\n💡 **Fix**: Update `LLM_MODEL=llama-3.1-8b-instant` in `backend/.env`"
        elif "tool_use_failed" in err or "failed_generation" in err:
            hint = "\n\n💡 **Tip**: Try rephrasing your question more simply."
        return {
            "answer":     f"⚠️ **Agent Error**: {err[:400]}{hint}",
            "sources":    [],
            "tool_calls": tool_calls_log,
        }

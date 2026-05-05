# 🧠 MySecondBrain

> **Personal Agentic Knowledge & Productivity Assistant**  
> Built with React + FastAPI + LangChain + ChromaDB + Google Calendar

---

## ✨ What It Does

MySecondBrain is a personal AI assistant that helps you **manage, search, and act on your knowledge**:

| Feature | Description |
|---|---|
| 📄 **Knowledge Ingestion** | Upload PDF, TXT, Markdown, DOCX files |
| 🔍 **Semantic Search (RAG)** | Ask natural language questions over your notes |
| 🤖 **Real Tool Calling** | LLM autonomously decides which of 7 tools to invoke |
| ✅ **Todo Manager** | Create & track todos manually or via AI |
| 🗓️ **Google Calendar** | Create real calendar events from natural language |
| 🌐 **Web Search** | Search the web for latest info (Tavily, optional) |
| 💬 **Persistent Chat** | Multi-turn conversation that survives page navigation |

---

## 🏗️ Tech Stack

```
Frontend   →  React 18 + Vite 5 + React Router + Axios
Backend    →  FastAPI (async) + Python 3.12
AI         →  LangChain + ChatGroq.bind_tools() + Tool Calling Loop
LLM        →  Groq (llama-3.1-8b-instant / llama-3.3-70b-versatile)
Embeddings →  langchain-huggingface / sentence-transformers (local, free)
Vector DB  →  ChromaDB (embedded, persistent)
Calendar   →  Google Calendar API v3 (OAuth2)
Web Search →  Tavily API (optional)
```

---

## 🚀 Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

# Install dependencies
pip install -r requirements.txt
pip install tzdata              # Windows only (timezone support)
```

### 2. Configure `.env`

Copy `backend/.env.example` → `backend/.env` and fill in:

```env
# Required — get free key at https://console.groq.com
GROQ_API_KEY=gsk_your_key_here

LLM_PROVIDER=groq
# Active Groq models (each has its own token quota):
# llama-3.3-70b-versatile  → 100K TPD (best quality)
# llama-3.1-8b-instant     → 500K TPD (fast, higher quota)
# gemma2-9b-it             → separate quota
LLM_MODEL=llama-3.1-8b-instant

EMBEDDING_PROVIDER=local    # free, offline, no API key needed

# Optional — get free key at https://app.tavily.com
TAVILY_API_KEY=tvly-your_key_here
```

### 3. Start Backend

```bash
# From backend/ directory (with venv active)
uvicorn main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

App runs at: **http://localhost:5173**

---

## 🎯 Example Queries

```
"Summarize my java notes"
"What topics are covered in my uploaded documents?"
"Extract action items from my meeting notes"
"What are my pending tasks?"
"Create a todo: Review API design | high priority"
"Prepare for LP interview at 6:00pm today"         ← creates Google Calendar event
"Search online for latest LangChain features"       ← web search
```

---

## 🛠️ Agent Tools (7 total)

The LLM autonomously decides which tools to call via `ChatGroq.bind_tools()`:

| Tool | What It Does |
|---|---|
| `rag_search` | Semantic search over ChromaDB knowledge base |
| `summarize_document` | Retrieves larger context (k=8) for summarization |
| `extract_action_items` | Finds tasks/todos in your notes |
| `create_todo` | Creates a new todo (JSON persistence) |
| `list_todos` | Lists pending/completed todos |
| `web_search` | Searches the web via Tavily API |
| `create_calendar_event` | Creates Google Calendar events from NL input |

### Tool Calling Flow
```
User message → LLM sees 7 tool schemas → decides tool_calls
    → Python executes tool → ToolMessage(result) fed back to LLM
    → LLM calls more tools OR generates final answer
    → Max 6 iterations (prevents infinite loops)
```

---

## 🗓️ Google Calendar Setup (Optional, 5 min)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create project → Enable **Google Calendar API**
3. Credentials → OAuth 2.0 → **Desktop App** → Download JSON
4. Save as `backend/credentials.json`
5. Add your Gmail to **Test Users** (OAuth consent screen)
6. Ask the agent: *"schedule X at 6pm today"* → browser opens for one-time consent
7. `token.json` saved — never asked again

---

## 📁 Project Structure

```
Rag_project/
├── backend/
│   ├── main.py                      # FastAPI app entry point
│   ├── requirements.txt
│   ├── .env                         # Your API keys (gitignored)
│   ├── credentials.json             # Google OAuth (gitignored)
│   ├── token.json                   # Google OAuth token (auto-generated)
│   └── app/
│       ├── config.py                # Pydantic settings
│       ├── api/routes/
│       │   ├── chat.py              # POST /api/chat/
│       │   ├── documents.py         # GET/POST /api/documents/
│       │   └── todos.py             # CRUD /api/todos/
│       ├── core/
│       │   ├── agent.py             # bind_tools() loop (real tool calling)
│       │   ├── rag.py               # ChromaDB retrieval
│       │   └── tools.py             # 7 LangChain @tool functions
│       ├── services/
│       │   ├── document_service.py  # Ingestion pipeline
│       │   ├── embedding_service.py # langchain-huggingface / OpenAI
│       │   └── calendar_service.py  # Google Calendar OAuth2 + NLP parser
│       └── models/
│           ├── chat.py              # Pydantic request/response models
│           └── document.py
├── frontend/
│   └── src/
│       ├── App.jsx                  # Root + routing + global chat state
│       ├── api.js                   # Axios client
│       ├── components/
│       │   ├── Sidebar.jsx          # Nav + backend status + tool list
│       │   ├── ChatMessage.jsx      # Markdown + tool call display
│       │   └── FileUpload.jsx       # Drag & drop upload
│       └── pages/
│           ├── Chat.jsx             # Chat UI (props-driven, state in App)
│           ├── Documents.jsx        # Knowledge base manager
│           └── Todos.jsx            # Task tracker
```

---

## 🔑 API Keys

| Service | Where to Get | Cost | Required? |
|---|---|---|---|
| **Groq** (LLM) | https://console.groq.com | Free tier | ✅ Yes |
| **OpenAI** (alt) | https://platform.openai.com | Paid | ❌ Either/Or |
| **Tavily** (web search) | https://app.tavily.com | Free tier | ❌ Optional |
| **Google Calendar** | https://console.cloud.google.com | Free | ❌ Optional |

---

## 💡 If You Hit Rate Limits

Groq free tier: **100K tokens/day per model**. Each model has its own quota — just switch:

```env
# In backend/.env — change this line, restart backend
LLM_MODEL=llama-3.1-8b-instant   # fresh 500K TPD quota
# LLM_MODEL=gemma2-9b-it         # another separate quota
```

No code change needed — restart backend to apply.

---

## 🎤 Architecture Highlights

- **Real Tool Calling**: Uses `ChatGroq.bind_tools()` — LLM autonomously decides which tools to invoke, not keyword matching. Same pattern as ChatGPT plugins and Amazon Q.
- **Agentic RAG**: Always retrieves from knowledge base first. Agent loops up to 6 times, calling tools until it has enough context to answer.
- **Recursive Chunking**: `RecursiveCharacterTextSplitter` (1000 chars, 150 overlap) — preserves semantic boundaries unlike fixed-size chunking.
- **Local-first Embeddings**: `all-MiniLM-L6-v2` via `langchain-huggingface` — 384-dim vectors, ~80MB model, fully offline, zero cost.
- **Chat History Persistence**: State lifted to `App.jsx` — survives React component unmount/remount on navigation.
- **NLP Calendar Parser**: Regex-based time extraction handles "6pm today", "tomorrow at 10am", "for 2 hours" across timezones (Windows-safe via `tzdata` package).

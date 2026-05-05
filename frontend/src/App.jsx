import React, { useEffect, useState, useRef } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import Sidebar from './components/Sidebar'
import Chat from './pages/Chat'
import Documents from './pages/Documents'
import Todos from './pages/Todos'
import { healthAPI } from './api'

// ── Welcome message (defined here so it never re-creates) ─────────────────────
const WELCOME_MSG = {
  role: 'assistant',
  content: `# 👋 Welcome to **MySecondBrain**!

I'm your personal AI knowledge assistant. I can:

- 🔍 **Search** your uploaded notes & documents (RAG)
- 📝 **Summarize** long documents instantly
- ✅ **Extract action items** from meeting notes
- 📋 **Create & list todos** from your conversations
- 🌐 **Search the web** for latest information

**Upload documents first** in the *Knowledge* tab, then ask me anything about them!

Try: *"Summarize my java notes"* or *"What are my pending tasks?"*`,
  timestamp: new Date().toISOString(),
  sources: [],
  tool_calls: [],
}

let SESSION_ID = `session_${Date.now()}`

export default function App() {
  const [backendStatus, setBackendStatus] = useState('checking')

  // ── Global chat state — persists across navigation ─────────────────────────
  const [messages, setMessages] = useState([WELCOME_MSG])
  const sessionIdRef = useRef(SESSION_ID)

  const clearChat = () => {
    sessionIdRef.current = `session_${Date.now()}`
    setMessages([WELCOME_MSG])
  }

  // ── Backend health polling ─────────────────────────────────────────────────
  useEffect(() => {
    const check = async () => {
      try {
        await healthAPI.check()
        setBackendStatus('online')
      } catch {
        setBackendStatus('offline')
      }
    }
    check()
    const interval = setInterval(check, 30000)
    return () => clearInterval(interval)
  }, [])

  return (
    <BrowserRouter>
      <div className="app-layout">
        <Sidebar backendStatus={backendStatus} />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Navigate to="/chat" replace />} />
            <Route
              path="/chat"
              element={
                <Chat
                  messages={messages}
                  setMessages={setMessages}
                  sessionId={sessionIdRef.current}
                  onClearChat={clearChat}
                />
              }
            />
            <Route path="/documents" element={<Documents />} />
            <Route path="/todos" element={<Todos />} />
          </Routes>
        </main>
      </div>

      <Toaster
        position="bottom-right"
        toastOptions={{
          style: {
            background: '#16161f',
            color: '#f1f0ff',
            border: '1px solid rgba(124,58,237,0.25)',
            borderRadius: '10px',
            fontSize: '13px',
            fontFamily: 'Inter, sans-serif',
          },
          success: { iconTheme: { primary: '#10b981', secondary: '#16161f' } },
          error:   { iconTheme: { primary: '#ef4444', secondary: '#16161f' } },
        }}
      />
    </BrowserRouter>
  )
}

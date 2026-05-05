import React, { useState, useRef, useEffect, useCallback } from 'react'
import {
  Send, Trash2, Sparkles, Bot, Lightbulb
} from 'lucide-react'
import { toast } from 'react-hot-toast'
import ChatMessage from '../components/ChatMessage'
import { chatAPI } from '../api'
import './Chat.css'

const SUGGESTIONS = [
  'Summarize my java notes',
  'Give examples from my uploaded documents',
  'Extract action items from my notes',
  'What are my pending tasks?',
  'What topics are covered in my documents?',
  'Create a todo: Review uploaded notes | high',
]

// ── Chat receives state from App.jsx (persists across navigation) ─────────────
export default function Chat({ messages, setMessages, sessionId, onClearChat }) {
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  // Focus input when returning to page
  useEffect(() => {
    setTimeout(() => inputRef.current?.focus(), 100)
  }, [])

  const sendMessage = useCallback(async (text) => {
    const userText = (text || input).trim()
    if (!userText || loading) return

    setInput('')
    setLoading(true)

    const userMsg = {
      role: 'user',
      content: userText,
      timestamp: new Date().toISOString(),
    }

    // Snapshot history before adding new message
    const historySnapshot = messages
      .filter(m => m.role !== 'system')
      .map(m => ({ role: m.role, content: m.content }))

    setMessages(prev => [...prev, userMsg])

    try {
      const res = await chatAPI.send(userText, historySnapshot, sessionId)
      const data = res.data
      const aiMsg = {
        role: 'assistant',
        content: data.answer,
        sources: data.sources || [],
        tool_calls: data.tool_calls || [],
        timestamp: new Date().toISOString(),
      }
      setMessages(prev => [...prev, aiMsg])
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Backend not reachable. Is FastAPI running?'
      toast.error(errMsg, { duration: 5000 })
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `⚠️ **Error:** ${errMsg}\n\nMake sure the FastAPI backend is running on port 8000.`,
        sources: [],
        tool_calls: [],
        timestamp: new Date().toISOString(),
      }])
    } finally {
      setLoading(false)
      setTimeout(() => inputRef.current?.focus(), 50)
    }
  }, [input, loading, messages, sessionId, setMessages])

  const onKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const handleClear = () => {
    onClearChat()
    toast.success('Chat cleared')
  }

  const isJustWelcome = messages.length === 1 && messages[0].role === 'assistant'

  return (
    <div className="chat-page">
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-left">
          <div className="chat-header-icon">
            <Bot size={18} />
          </div>
          <div>
            <h1 className="chat-title">AI Assistant</h1>
            <p className="chat-subtitle">Powered by Agentic RAG + Tool Calling</p>
          </div>
        </div>
        <div className="chat-header-actions">
          <button id="clear-chat-btn" className="btn btn-ghost btn-sm" onClick={handleClear} title="Clear chat">
            <Trash2 size={14} />
            Clear
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        <div className="chat-messages-inner">
          {messages.map((msg, i) => (
            <ChatMessage key={i} message={msg} />
          ))}
          {loading && <ChatMessage isTyping />}
          <div ref={bottomRef} />
        </div>
      </div>

      {/* Suggestions (show when only welcome message) */}
      {isJustWelcome && !loading && (
        <div className="suggestions-bar">
          <div className="suggestions-label">
            <Lightbulb size={12} />
            <span>Try asking</span>
          </div>
          <div className="suggestions-list">
            {SUGGESTIONS.map((s, i) => (
              <button
                key={i}
                id={`suggestion-${i}`}
                className="suggestion-chip"
                onClick={() => sendMessage(s)}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="chat-input-area">
        <div className="chat-input-box">
          <textarea
            ref={inputRef}
            id="chat-input"
            className="chat-textarea"
            placeholder="Ask anything about your knowledge base…"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            rows={1}
            disabled={loading}
          />
          <button
            id="send-btn"
            className={`send-btn ${(!input.trim() || loading) ? 'disabled' : ''}`}
            onClick={() => sendMessage()}
            disabled={!input.trim() || loading}
          >
            {loading
              ? <div className="spinner" style={{ width: 16, height: 16 }} />
              : <Send size={16} />
            }
          </button>
        </div>
        <p className="chat-input-hint">
          <Sparkles size={11} />
          Agent searches your notes, creates todos, and answers from your knowledge base
        </p>
      </div>
    </div>
  )
}

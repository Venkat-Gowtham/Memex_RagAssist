import React, { useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { Brain, User, ChevronDown, Wrench, FileText, ExternalLink } from 'lucide-react'
import './ChatMessage.css'

function TypingIndicator() {
  return (
    <div className="chat-message assistant animate-fadeInUp">
      <div className="message-avatar assistant-avatar">
        <Brain size={16} />
      </div>
      <div className="message-body">
        <div className="typing-bubble">
          <span className="typing-dot" />
          <span className="typing-dot" />
          <span className="typing-dot" />
        </div>
      </div>
    </div>
  )
}

function ToolCallBlock({ toolCall, index }) {
  const [open, setOpen] = React.useState(false)
  const toolColors = {
    rag_search: '#7c3aed',
    summarize_document: '#06b6d4',
    extract_action_items: '#f59e0b',
    create_todo: '#10b981',
    list_todos: '#10b981',
    web_search: '#ef4444',
  }
  const color = toolColors[toolCall.tool_name] || '#a09eb5'

  return (
    <div className="tool-call-block" style={{ '--tool-color': color }}>
      <button className="tool-call-header" onClick={() => setOpen(!open)}>
        <div className="tool-call-left">
          <Wrench size={12} />
          <span className="tool-name">{toolCall.tool_name}</span>
          <span className="tool-index">#{index + 1}</span>
        </div>
        <ChevronDown size={13} className={`tool-chevron ${open ? 'open' : ''}`} />
      </button>
      {open && (
        <div className="tool-call-body">
          <div className="tool-section">
            <span className="tool-section-label">Input</span>
            <pre className="tool-code">{JSON.stringify(toolCall.input, null, 2)}</pre>
          </div>
          <div className="tool-section">
            <span className="tool-section-label">Output</span>
            <pre className="tool-code">{toolCall.output}</pre>
          </div>
        </div>
      )}
    </div>
  )
}

function SourceCard({ source }) {
  return (
    <div className="source-card">
      <FileText size={12} />
      <div className="source-info">
        <span className="source-filename">{source.filename}</span>
        <span className="source-chunk">{source.chunk?.slice(0, 100)}…</span>
      </div>
      <div className="source-score">{Math.round(source.score * 100)}%</div>
    </div>
  )
}

export default function ChatMessage({ message, isTyping }) {
  if (isTyping) return <TypingIndicator />

  const isUser = message.role === 'user'
  const hasTools = message.tool_calls?.length > 0
  const hasSources = message.sources?.length > 0

  return (
    <div className={`chat-message ${isUser ? 'user' : 'assistant'} animate-fadeInUp`}>
      <div className={`message-avatar ${isUser ? 'user-avatar' : 'assistant-avatar'}`}>
        {isUser ? <User size={15} /> : <Brain size={16} />}
      </div>

      <div className="message-body">
        {/* Tool calls (collapsed by default) */}
        {hasTools && (
          <div className="tool-calls-container">
            {message.tool_calls.map((tc, i) => (
              <ToolCallBlock key={i} toolCall={tc} index={i} />
            ))}
          </div>
        )}

        {/* Main content */}
        <div className={`message-bubble ${isUser ? 'user-bubble' : 'assistant-bubble'}`}>
          {isUser ? (
            <p className="user-text">{message.content}</p>
          ) : (
            <div className="prose">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>
          )}
        </div>

        {/* Sources */}
        {hasSources && (
          <div className="sources-container">
            <div className="sources-label">
              <FileText size={11} />
              <span>Sources from your knowledge base</span>
            </div>
            <div className="sources-list">
              {message.sources.map((src, i) => (
                <SourceCard key={i} source={src} />
              ))}
            </div>
          </div>
        )}

        {/* Timestamp */}
        <div className="message-meta">
          {message.timestamp && (
            <span className="message-time">
              {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          )}
        </div>
      </div>
    </div>
  )
}

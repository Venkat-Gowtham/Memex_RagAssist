import React from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  Brain, MessageSquare, FolderOpen, CheckSquare,
  Sparkles, Zap, Database
} from 'lucide-react'
import './Sidebar.css'

const navItems = [
  { to: '/chat',      icon: MessageSquare, label: 'Chat',      badge: 'AI'   },
  { to: '/documents', icon: FolderOpen,    label: 'Knowledge', badge: null   },
  { to: '/todos',     icon: CheckSquare,   label: 'Todos',     badge: null   },
]

export default function Sidebar({ backendStatus }) {
  return (
    <aside className="sidebar">
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="logo-icon">
          <Brain size={22} className="logo-brain" />
        </div>
        <div className="logo-text">
          <span className="logo-name">SecondBrain</span>
          <span className="logo-tag">AI Assistant</span>
        </div>
      </div>

      {/* Status indicator */}
      <div className="backend-status">
        <div className={`status-dot ${backendStatus === 'online' ? 'online' : backendStatus === 'checking' ? 'checking' : 'offline'}`} />
        <span className="status-label">
          {backendStatus === 'online' ? 'Backend connected' :
           backendStatus === 'checking' ? 'Connecting...' : 'Backend offline'}
        </span>
      </div>

      {/* Navigation */}
      <nav className="sidebar-nav">
        <div className="nav-section-label">Navigation</div>
        {navItems.map(({ to, icon: Icon, label, badge }) => (
          <NavLink
            key={to}
            to={to}
            id={`nav-${label.toLowerCase()}`}
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
          >
            <span className="nav-icon">
              <Icon size={18} />
            </span>
            <span className="nav-label">{label}</span>
            {badge && <span className="nav-badge">{badge}</span>}
          </NavLink>
        ))}
      </nav>

      {/* Agent capabilities */}
      <div className="sidebar-section">
        <div className="nav-section-label">Agent Tools</div>
        <div className="agent-tools">
          <div className="agent-tool">
            <Zap size={13} />
            <span>RAG Search</span>
          </div>
          <div className="agent-tool">
            <Database size={13} />
            <span>ChromaDB</span>
          </div>
          <div className="agent-tool">
            <Sparkles size={13} />
            <span>Tool Calling</span>
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="sidebar-footer">
        <div className="sidebar-footer-text">
          <span className="gradient-text">MySecondBrain</span>
          <span className="footer-version">v1.0.0 — Agentic RAG</span>
        </div>
      </div>
    </aside>
  )
}

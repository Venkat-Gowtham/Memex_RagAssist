import React, { useEffect, useState, useCallback } from 'react'
import {
  CheckSquare, Plus, Trash2, RefreshCw, Check,
  AlertCircle, Filter, Calendar
} from 'lucide-react'
import { toast } from 'react-hot-toast'
import { todosAPI } from '../api'
import './Todos.css'

const PRIORITY_META = {
  high:   { label: 'High',   cls: 'badge-danger',   dot: '#ef4444' },
  medium: { label: 'Medium', cls: 'badge-warning',  dot: '#f59e0b' },
  low:    { label: 'Low',    cls: 'badge-info',     dot: '#06b6d4' },
}

function TodoItem({ todo, onToggle, onDelete }) {
  const [loading, setLoading] = useState(false)
  const meta = PRIORITY_META[todo.priority] || PRIORITY_META.medium

  const handleToggle = async () => {
    setLoading(true)
    try {
      await onToggle(todo.id, !todo.completed)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async () => {
    setLoading(true)
    try {
      await onDelete(todo.id)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={`todo-item animate-fadeInUp ${todo.completed ? 'completed' : ''}`}>
      {/* Priority dot */}
      <div className="priority-dot" style={{ background: meta.dot }} />

      {/* Checkbox */}
      <button
        id={`toggle-todo-${todo.id}`}
        className={`todo-checkbox ${todo.completed ? 'checked' : ''}`}
        onClick={handleToggle}
        disabled={loading}
      >
        {todo.completed && <Check size={11} />}
      </button>

      {/* Content */}
      <div className="todo-content">
        <span className="todo-title">{todo.title}</span>
        {todo.description && (
          <span className="todo-desc">{todo.description}</span>
        )}
        <div className="todo-meta">
          <span className={`badge ${meta.cls}`}>{meta.label}</span>
          <span className="todo-date">
            <Calendar size={10} />
            {new Date(todo.created_at).toLocaleDateString('en-IN', {
              day: '2-digit', month: 'short'
            })}
          </span>
        </div>
      </div>

      {/* Delete */}
      <button
        id={`delete-todo-${todo.id}`}
        className="btn btn-icon btn-ghost todo-delete"
        onClick={handleDelete}
        disabled={loading}
      >
        {loading
          ? <div className="spinner" style={{ width: 12, height: 12 }} />
          : <Trash2 size={13} />
        }
      </button>
    </div>
  )
}

function AddTodoForm({ onAdd }) {
  const [title, setTitle] = useState('')
  const [desc, setDesc] = useState('')
  const [priority, setPriority] = useState('medium')
  const [open, setOpen] = useState(false)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!title.trim()) return
    setLoading(true)
    try {
      await onAdd({ title: title.trim(), description: desc.trim(), priority })
      setTitle('')
      setDesc('')
      setPriority('medium')
      setOpen(false)
      toast.success('Todo created!')
    } catch {
      toast.error('Failed to create todo')
    } finally {
      setLoading(false)
    }
  }

  if (!open) {
    return (
      <button id="add-todo-btn" className="btn btn-primary add-todo-trigger" onClick={() => setOpen(true)}>
        <Plus size={16} />
        Add Todo
      </button>
    )
  }

  return (
    <form className="add-todo-form glass-card" onSubmit={handleSubmit}>
      <input
        id="todo-title-input"
        className="input"
        placeholder="Todo title…"
        value={title}
        onChange={e => setTitle(e.target.value)}
        autoFocus
        required
      />
      <input
        id="todo-desc-input"
        className="input"
        placeholder="Description (optional)"
        value={desc}
        onChange={e => setDesc(e.target.value)}
      />
      <div className="add-todo-footer">
        <div className="priority-select">
          {['low', 'medium', 'high'].map(p => (
            <button
              key={p}
              type="button"
              className={`priority-chip ${priority === p ? 'active' : ''} ${PRIORITY_META[p].cls}`}
              onClick={() => setPriority(p)}
            >
              {PRIORITY_META[p].label}
            </button>
          ))}
        </div>
        <div className="add-todo-actions">
          <button type="button" className="btn btn-ghost btn-sm" onClick={() => setOpen(false)}>
            Cancel
          </button>
          <button id="submit-todo-btn" type="submit" className="btn btn-primary btn-sm" disabled={loading || !title.trim()}>
            {loading ? <div className="spinner" style={{ width: 14, height: 14 }} /> : <Plus size={14} />}
            Add
          </button>
        </div>
      </div>
    </form>
  )
}

export default function Todos() {
  const [todos, setTodos] = useState([])
  const [filter, setFilter] = useState('all') // all | pending | completed
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchTodos = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await todosAPI.list('all')
      setTodos(res.data.todos || [])
    } catch {
      setError('Cannot reach backend. Is FastAPI running?')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchTodos() }, [fetchTodos])

  const handleAdd = async (todo) => {
    const res = await todosAPI.create(todo)
    setTodos(prev => [res.data, ...prev])
  }

  const handleToggle = async (id, completed) => {
    const res = await todosAPI.update(id, { completed })
    setTodos(prev => prev.map(t => t.id === id ? res.data : t))
  }

  const handleDelete = async (id) => {
    await todosAPI.delete(id)
    setTodos(prev => prev.filter(t => t.id !== id))
    toast.success('Todo deleted')
  }

  const filtered = todos.filter(t => {
    if (filter === 'pending') return !t.completed
    if (filter === 'completed') return t.completed
    return true
  })

  const pendingCount = todos.filter(t => !t.completed).length
  const doneCount = todos.filter(t => t.completed).length

  return (
    <div className="todos-page">
      {/* Header */}
      <div className="page-header">
        <div className="page-header-left">
          <div className="page-header-icon" style={{ background: 'linear-gradient(135deg, #10b981, #06b6d4)' }}>
            <CheckSquare size={18} />
          </div>
          <div>
            <h1 className="page-title">Todos</h1>
            <p className="page-subtitle">{pendingCount} pending · {doneCount} done</p>
          </div>
        </div>
        <button id="refresh-todos-btn" className="btn btn-ghost btn-sm" onClick={fetchTodos}>
          <RefreshCw size={14} className={loading ? 'spin-icon' : ''} />
          Refresh
        </button>
      </div>

      <div className="todos-content">
        {/* Stats */}
        <div className="todos-stats">
          <div className="stat-card glass-card">
            <div className="stat-value">{todos.length}</div>
            <div className="stat-label">Total</div>
          </div>
          <div className="stat-card glass-card">
            <div className="stat-value" style={{ color: '#f59e0b' }}>{pendingCount}</div>
            <div className="stat-label">Pending</div>
          </div>
          <div className="stat-card glass-card">
            <div className="stat-value" style={{ color: '#10b981' }}>{doneCount}</div>
            <div className="stat-label">Done</div>
          </div>
          <div className="stat-card glass-card">
            <div className="stat-value" style={{ color: '#ef4444' }}>
              {todos.filter(t => t.priority === 'high' && !t.completed).length}
            </div>
            <div className="stat-label">High Priority</div>
          </div>
        </div>

        {/* Add form */}
        <AddTodoForm onAdd={handleAdd} />

        {/* Filter tabs */}
        <div className="filter-tabs">
          <Filter size={13} style={{ color: 'var(--text-muted)' }} />
          {['all', 'pending', 'completed'].map(f => (
            <button
              key={f}
              id={`filter-${f}`}
              className={`filter-tab ${filter === f ? 'active' : ''}`}
              onClick={() => setFilter(f)}
            >
              {f.charAt(0).toUpperCase() + f.slice(1)}
              {f === 'all' && todos.length > 0 && <span className="filter-count">{todos.length}</span>}
              {f === 'pending' && pendingCount > 0 && <span className="filter-count">{pendingCount}</span>}
              {f === 'completed' && doneCount > 0 && <span className="filter-count">{doneCount}</span>}
            </button>
          ))}
        </div>

        {/* Error */}
        {error && (
          <div className="docs-error">
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}

        {/* Loading */}
        {loading && !error && (
          <div className="docs-loading">
            <div className="spinner" />
            <span>Loading todos…</span>
          </div>
        )}

        {/* Empty */}
        {!loading && !error && filtered.length === 0 && (
          <div className="todos-empty">
            <CheckSquare size={36} style={{ color: 'var(--text-muted)' }} />
            <p style={{ color: 'var(--text-secondary)', fontWeight: 600 }}>
              {filter === 'all' ? 'No todos yet — add one above or ask the AI!' :
               filter === 'pending' ? 'All caught up! 🎉' : 'Nothing completed yet.'}
            </p>
          </div>
        )}

        {/* List */}
        {filtered.length > 0 && (
          <div className="todos-list">
            {filtered.map(todo => (
              <TodoItem
                key={todo.id}
                todo={todo}
                onToggle={handleToggle}
                onDelete={handleDelete}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

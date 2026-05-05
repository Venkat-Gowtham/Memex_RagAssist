import React, { useEffect, useState, useCallback } from 'react'
import {
  FolderOpen, Trash2, RefreshCw, FileText, FileType,
  Database, Clock, Hash, AlertCircle
} from 'lucide-react'
import { toast } from 'react-hot-toast'
import FileUpload from '../components/FileUpload'
import { documentsAPI } from '../api'
import './Documents.css'

function formatBytes(bytes) {
  if (!bytes) return '0 B'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function formatDate(iso) {
  if (!iso) return '—'
  return new Date(iso).toLocaleDateString('en-IN', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

const EXT_COLORS = {
  pdf: '#ef4444', txt: '#06b6d4', md: '#a855f7',
  markdown: '#a855f7', docx: '#3b82f6',
}

function DocCard({ doc, onDelete }) {
  const [deleting, setDeleting] = useState(false)
  const ext = doc.file_type?.toUpperCase() || '?'
  const color = EXT_COLORS[doc.file_type] || '#a09eb5'

  const handleDelete = async () => {
    if (!window.confirm(`Delete "${doc.filename}" from your knowledge base?`)) return
    setDeleting(true)
    try {
      await documentsAPI.delete(doc.id)
      toast.success('Document removed')
      onDelete(doc.id)
    } catch {
      toast.error('Failed to delete')
      setDeleting(false)
    }
  }

  return (
    <div className="doc-card glass-card animate-fadeInUp">
      <div className="doc-card-top">
        <div className="doc-type-badge" style={{ '--ext-color': color }}>
          <FileText size={14} />
          <span>{ext}</span>
        </div>
        <button
          id={`delete-doc-${doc.id}`}
          className="btn btn-icon btn-danger btn-sm"
          onClick={handleDelete}
          disabled={deleting}
          title="Delete document"
        >
          {deleting
            ? <div className="spinner" style={{ width: 12, height: 12 }} />
            : <Trash2 size={13} />
          }
        </button>
      </div>

      <h3 className="doc-filename" title={doc.filename}>{doc.filename}</h3>

      <div className="doc-stats">
        <div className="doc-stat">
          <Hash size={11} />
          <span>{doc.chunk_count} chunks</span>
        </div>
        <div className="doc-stat">
          <Database size={11} />
          <span>{formatBytes(doc.size_bytes)}</span>
        </div>
        <div className="doc-stat">
          <Clock size={11} />
          <span>{formatDate(doc.uploaded_at)}</span>
        </div>
      </div>
    </div>
  )
}

export default function Documents() {
  const [docs, setDocs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchDocs = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await documentsAPI.list()
      setDocs(res.data.documents || [])
    } catch (err) {
      setError('Cannot reach backend. Make sure FastAPI is running on port 8000.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchDocs() }, [fetchDocs])

  const handleDelete = (id) => setDocs(prev => prev.filter(d => d.id !== id))

  return (
    <div className="documents-page">
      {/* Header */}
      <div className="page-header">
        <div className="page-header-left">
          <div className="page-header-icon">
            <FolderOpen size={18} />
          </div>
          <div>
            <h1 className="page-title">Knowledge Base</h1>
            <p className="page-subtitle">
              {docs.length} document{docs.length !== 1 ? 's' : ''} indexed in ChromaDB
            </p>
          </div>
        </div>
        <button id="refresh-docs-btn" className="btn btn-ghost btn-sm" onClick={fetchDocs}>
          <RefreshCw size={14} className={loading ? 'spin-icon' : ''} />
          Refresh
        </button>
      </div>

      <div className="documents-content">
        {/* Upload Section */}
        <div className="upload-section glass-card">
          <div className="upload-section-title">
            <FileType size={16} />
            <span>Add to Knowledge Base</span>
          </div>
          <FileUpload onUploadSuccess={fetchDocs} />
        </div>

        {/* Documents grid */}
        <div className="docs-section">
          <div className="docs-section-header">
            <span className="docs-section-title">Indexed Documents</span>
            {docs.length > 0 && (
              <span className="badge badge-purple">{docs.length} total</span>
            )}
          </div>

          {error && (
            <div className="docs-error">
              <AlertCircle size={16} />
              <span>{error}</span>
            </div>
          )}

          {loading && !error && (
            <div className="docs-loading">
              <div className="spinner" />
              <span>Loading knowledge base…</span>
            </div>
          )}

          {!loading && !error && docs.length === 0 && (
            <div className="docs-empty">
              <div className="docs-empty-icon">
                <Database size={32} />
              </div>
              <p className="docs-empty-title">No documents yet</p>
              <p className="docs-empty-sub">
                Upload your notes, PDFs, or markdown files above to start building your knowledge base.
              </p>
            </div>
          )}

          {docs.length > 0 && (
            <div className="docs-grid">
              {docs.map(doc => (
                <DocCard key={doc.id} doc={doc} onDelete={handleDelete} />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

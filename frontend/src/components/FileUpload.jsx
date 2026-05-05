import React, { useCallback, useState } from 'react'
import { Upload, FileText, CheckCircle, AlertCircle, X, Loader } from 'lucide-react'
import { documentsAPI } from '../api'
import './FileUpload.css'

const ALLOWED = ['pdf', 'txt', 'md', 'markdown', 'docx']

function getFileExt(name) {
  return name.split('.').pop().toLowerCase()
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

export default function FileUpload({ onUploadSuccess }) {
  const [dragging, setDragging] = useState(false)
  const [files, setFiles] = useState([]) // [{file, status, message}]

  const processFiles = useCallback(async (rawFiles) => {
    const newFiles = Array.from(rawFiles).map(f => ({
      id: Math.random().toString(36).slice(2),
      file: f,
      status: 'pending', // pending | uploading | done | error
      message: '',
    }))
    setFiles(prev => [...prev, ...newFiles])

    for (const entry of newFiles) {
      const ext = getFileExt(entry.file.name)
      if (!ALLOWED.includes(ext)) {
        setFiles(prev => prev.map(f =>
          f.id === entry.id ? { ...f, status: 'error', message: `Unsupported type .${ext}` } : f
        ))
        continue
      }

      setFiles(prev => prev.map(f =>
        f.id === entry.id ? { ...f, status: 'uploading' } : f
      ))

      try {
        const res = await documentsAPI.upload(entry.file)
        setFiles(prev => prev.map(f =>
          f.id === entry.id
            ? { ...f, status: 'done', message: res.data.message }
            : f
        ))
        onUploadSuccess?.()
      } catch (err) {
        const msg = err.response?.data?.detail || 'Upload failed'
        setFiles(prev => prev.map(f =>
          f.id === entry.id ? { ...f, status: 'error', message: msg } : f
        ))
      }
    }
  }, [onUploadSuccess])

  const onDrop = useCallback((e) => {
    e.preventDefault()
    setDragging(false)
    processFiles(e.dataTransfer.files)
  }, [processFiles])

  const onFileInput = (e) => {
    if (e.target.files?.length) processFiles(e.target.files)
    e.target.value = ''
  }

  const removeFile = (id) => setFiles(prev => prev.filter(f => f.id !== id))

  return (
    <div className="file-upload-wrapper">
      {/* Drop zone */}
      <label
        id="file-dropzone"
        className={`dropzone ${dragging ? 'dragging' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        htmlFor="file-input"
      >
        <input
          id="file-input"
          type="file"
          multiple
          accept=".pdf,.txt,.md,.markdown,.docx"
          className="file-input-hidden"
          onChange={onFileInput}
        />
        <div className="dropzone-icon">
          <Upload size={28} />
        </div>
        <p className="dropzone-title">Drop files here or click to browse</p>
        <p className="dropzone-sub">PDF, TXT, Markdown, DOCX — max 50 MB</p>
      </label>

      {/* File list */}
      {files.length > 0 && (
        <div className="upload-list">
          {files.map(entry => (
            <div key={entry.id} className={`upload-item status-${entry.status}`}>
              <div className="upload-item-icon">
                {entry.status === 'uploading' && <Loader size={14} className="spin-icon" />}
                {entry.status === 'done' && <CheckCircle size={14} />}
                {entry.status === 'error' && <AlertCircle size={14} />}
                {entry.status === 'pending' && <FileText size={14} />}
              </div>
              <div className="upload-item-info">
                <span className="upload-filename">{entry.file.name}</span>
                <span className="upload-meta">
                  {entry.message || (entry.status === 'uploading' ? 'Uploading & embedding…' : formatBytes(entry.file.size))}
                </span>
              </div>
              {entry.status !== 'uploading' && (
                <button className="upload-remove btn btn-icon btn-ghost" onClick={() => removeFile(entry.id)}>
                  <X size={13} />
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

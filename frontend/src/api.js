import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000, // 2 min for long agent chains
  headers: { 'Content-Type': 'application/json' },
})

// ── Chat ───────────────────────────────────────────────────────────────────────
export const chatAPI = {
  send: (message, history = [], sessionId = 'default') =>
    api.post('/chat/', { message, history, session_id: sessionId }),
}

// ── Documents ──────────────────────────────────────────────────────────────────
export const documentsAPI = {
  upload: (file) => {
    const form = new FormData()
    form.append('file', file)
    return api.post('/documents/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  list: () => api.get('/documents/'),
  delete: (docId) => api.delete(`/documents/${docId}`),
}

// ── Todos ──────────────────────────────────────────────────────────────────────
export const todosAPI = {
  list: (status = 'all') => api.get(`/todos/?status=${status}`),
  create: (todo) => api.post('/todos/', todo),
  update: (id, update) => api.patch(`/todos/${id}`, update),
  delete: (id) => api.delete(`/todos/${id}`),
}

// ── Health ─────────────────────────────────────────────────────────────────────
export const healthAPI = {
  check: () => api.get('/health'),
}

export default api

import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(err)
  }
)

// ---- Auth ----
export const registerUser = (email, password, full_name) =>
  api.post('/auth/register', { email, password, full_name }).then((r) => r.data)

export const loginUser = (email, password) => {
  const form = new URLSearchParams()
  form.append('username', email)
  form.append('password', password)
  return api
    .post('/auth/login', form, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })
    .then((r) => r.data)
}

export const getMe = () => api.get('/auth/me').then((r) => r.data)

// ---- Documents ----
export const listDocuments = () => api.get('/documents').then((r) => r.data)

export const uploadDocument = (file, onProgress) => {
  const form = new FormData()
  form.append('file', file)
  return api
    .post('/documents/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (evt) => onProgress?.(Math.round((evt.loaded / evt.total) * 100)),
    })
    .then((r) => r.data)
}

export const deleteDocument = (id) => api.delete(`/documents/${id}`)

// ---- Chat ----
export const sendChatMessage = (payload) => api.post('/chat', payload).then((r) => r.data)

export const listConversations = () => api.get('/chat/conversations').then((r) => r.data)

export const getConversationMessages = (id) =>
  api.get(`/chat/conversations/${id}/messages`).then((r) => r.data)

// ---- Reports ----
export const generateReport = (payload) => api.post('/reports', payload).then((r) => r.data)

export const listReports = () => api.get('/reports').then((r) => r.data)

export const getReport = (id) => api.get(`/reports/${id}`).then((r) => r.data)

// ---- Admin ----
export const getAdminStats = () => api.get('/admin/stats').then((r) => r.data)
export const listUsers = () => api.get('/admin/users').then((r) => r.data)
export const listEvaluations = () => api.get('/admin/evaluations').then((r) => r.data)

export default api

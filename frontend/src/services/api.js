import axios from 'axios';

// Use relative URL — Vite dev proxy forwards /api → http://localhost:8000/api
// This avoids any browser CORS preflight issues
const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000, // 60s timeout (LLM can be slow)
});

export const chatAPI = {
  sendMessage: (message, interactionId = null) =>
    api.post('/chat', { message, interaction_id: interactionId }),
};

export const interactionAPI = {
  create: (data) => api.post('/interactions', data),
  list: (params) => api.get('/interactions', { params }),
  get: (id) => api.get(`/interactions/${id}`),
  update: (id, data) => api.put(`/interactions/${id}`, data),
  delete: (id) => api.delete(`/interactions/${id}`),
};

export const hcpAPI = {
  search: (q) => api.get('/hcps/search', { params: { q } }),
  list: () => api.get('/hcps'),
};

export default api;

import axios from 'axios';

const API_BASE = '/api';

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  // System Health
  async checkHealth() {
    const res = await apiClient.get('/health');
    return res.data;
  },

  // Document Management
  async listDocuments() {
    const res = await apiClient.get('/documents');
    return res.data;
  },

  async uploadDocument(file, onUploadProgress) {
    const formData = new FormData();
    formData.append('file', file);
    const res = await apiClient.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onUploadProgress && progressEvent.total) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onUploadProgress(percent);
        }
      },
    });
    return res.data;
  },

  async deleteDocument(docId) {
    const res = await apiClient.delete(`/documents/${docId}`);
    return res.data;
  },

  // RAG Chat
  async queryChat({ query, docId = null, topK = 4, similarityThreshold = 0.30 }) {
    const payload = {
      query,
      doc_id: docId || null,
      top_k: topK,
      similarity_threshold: similarityThreshold,
    };
    const res = await apiClient.post('/chat/query', payload);
    return res.data;
  },

  async clearChat() {
    const res = await apiClient.post('/chat/clear');
    return res.data;
  },
};

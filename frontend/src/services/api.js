import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    let message = 'An error occurred';

    // Handle network errors
    if (error.code === 'ERR_NETWORK' || !error.response) {
      message = 'Backend server not running on port 8000. Please start the backend server.';
      return Promise.reject(new Error(message));
    }

    // Handle response errors
    const detail = error.response?.data?.detail;

    if (detail) {
      // Handle array errors (Pydantic validation errors)
      if (Array.isArray(detail)) {
        message = detail.map(d => d.msg || d.message || String(d)).join(', ');
      }
      // Handle string errors
      else if (typeof detail === 'string') {
        message = detail;
      }
      // Handle object errors
      else if (typeof detail === 'object') {
        message = detail.message || detail.msg || JSON.stringify(detail);
      }
    } else {
      // Fallback to error message
      message = error.message || 'An error occurred';
    }

    return Promise.reject(new Error(message));
  }
);

export const chatApi = {
  sendMessage: async (data) => {
    console.log('API sendMessage - Request data:', data);
    console.log('API sendMessage - History:', data.history);
    console.log('API sendMessage - History length:', data.history?.length);
    const result = await api.post('/api/chat', data);
    console.log('API sendMessage - Response:', result);
    return result;
  },

  checkHealth: async () => {
    return api.get('/health');
  },
};

export default api;

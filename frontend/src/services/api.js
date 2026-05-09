import axios from 'axios';

const API_BASE_URL =
  import.meta.env.VITE_API_URL ||
  'https://shl-assessment-recommender-production-f2fd.up.railway.app';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    let message = 'Something went wrong';

    if (error.code === 'ERR_NETWORK' || !error.response) {
      message = 'Unable to connect to backend server.';
      return Promise.reject(new Error(message));
    }

    if (error.code === 'ECONNABORTED') {
      message = 'Request timeout. Please try again.';
      return Promise.reject(new Error(message));
    }

    const detail = error.response?.data?.detail;
    if (detail) {
      if (Array.isArray(detail)) {
        message = detail.map((d) => d.msg || d.message || String(d)).join(', ');
      } else if (typeof detail === 'string') {
        message = detail;
      } else if (typeof detail === 'object') {
        message = detail.message || detail.msg || JSON.stringify(detail);
      }
    } else {
      message = error.message || 'An error occurred';
    }

    return Promise.reject(new Error(message));
  }
);

export const chatApi = {
  sendMessage: async (data) => {
    const result = await api.post('/api/chat', data);
    return result;
  },

  checkHealth: async () => {
    return api.get('/health');
  },
};

export default api;
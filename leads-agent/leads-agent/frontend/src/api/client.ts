/** Axios instance with interceptors for the API client. */

import axios from 'axios';
import { API_BASE_URL } from '../utils/constants';

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor: unwrap the unified response format
client.interceptors.response.use(
  (response) => {
    const data = response.data;
    // If the API returns {code, data, message}, check for errors
    if (data && typeof data.code === 'number' && data.code !== 0) {
      return Promise.reject(new Error(data.message || 'Unknown API error'));
    }
    return response;
  },
  (error) => {
    if (error.response) {
      const message = error.response.data?.message || error.response.statusText;
      return Promise.reject(new Error(message));
    }
    if (error.request) {
      return Promise.reject(new Error('Network error: no response received'));
    }
    return Promise.reject(error);
  },
);

export default client;

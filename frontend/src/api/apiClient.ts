import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';
import { useAuthStore, setAuthToken } from '../stores/authStore';

const BASE_URL = 'http://localhost:8000/api/v1';

// Create axios instance
export const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor: inject JWT token
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = useAuthStore.getState().token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  }
);

// Response interceptor: handle 401/403 errors
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401 || error.response?.status === 403) {
      // Logout user immediately
      setAuthToken(null);
      // Redirect to login asynchronously to avoid blocking error handling
      setTimeout(() => {
        window.location.href = '/login';
      }, 0);
    }
    return Promise.reject(error);
  }
);

// Auth endpoints
export const authApi = {
  login: async (email: string, password: string) => {
    const response = await apiClient.post('/auth/login', { email, password });
    
    // Validate response shape
    if (!response.data || typeof response.data !== 'object') {
      throw new Error('Invalid server response');
    }
    
    const { token, user } = response.data;
    
    if (!token || typeof token !== 'string') {
      throw new Error('Server response missing or invalid token');
    }
    
    if (!user || typeof user !== 'object') {
      throw new Error('Server response missing or invalid user data');
    }
    
    setAuthToken(token, user);
    return response.data;
  },
  
  register: async (email: string, password: string, name: string) => {
    const response = await apiClient.post('/auth/register', { email, password, name });
    return response.data;
  },
};

// Shipments endpoints
export const shipmentsApi = {
  list: async (params?: Record<string, any>) => {
    const response = await apiClient.get('/shipments', { params });
    return response.data;
  },
  
  detail: async (id: string) => {
    const response = await apiClient.get(`/shipments/${id}`);
    return response.data;
  },
  
  create: async (data: Record<string, any>) => {
    const response = await apiClient.post('/shipments', data);
    return response.data;
  },
  
  events: async (id: string) => {
    const response = await apiClient.get(`/shipments/${id}/events`);
    return response.data;
  },
};

// Deliveries endpoints
export const deliveriesApi = {
  list: async (params?: Record<string, any>) => {
    const response = await apiClient.get('/deliveries', { params });
    return response.data;
  },
  
  detail: async (id: string) => {
    const response = await apiClient.get(`/deliveries/${id}`);
    return response.data;
  },
  
  update: async (id: string, data: Record<string, any>) => {
    const response = await apiClient.patch(`/deliveries/${id}`, data);
    return response.data;
  },
  
  assign: async (deliveryId: string, driverId: string) => {
    const response = await apiClient.post(`/deliveries/${deliveryId}/assign`, { driverId });
    return response.data;
  },
};

// Profile endpoints
export const profileApi = {
  getProfile: async () => {
    const response = await apiClient.get('/auth/profile');
    return response.data;
  },
  
  updateProfile: async (data: Record<string, any>) => {
    const response = await apiClient.patch('/auth/profile', data);
    return response.data;
  },
  
  changePassword: async (currentPassword: string, newPassword: string) => {
    const response = await apiClient.post('/auth/change-password', {
      currentPassword,
      newPassword,
    });
    return response.data;
  },
};

// Analytics endpoints
export const analyticsApi = {
  getShipmentsAnalytics: async (params?: Record<string, any>) => {
    const response = await apiClient.get('/analytics/shipments/', { params });
    return response.data;
  },
  
  getDeliveriesAnalytics: async (params?: Record<string, any>) => {
    const response = await apiClient.get('/analytics/deliveries/', { params });
    return response.data;
  },
};

// Reports endpoints
export const reportsApi = {
  getReport: async (reportType: string, params?: Record<string, any>) => {
    const response = await apiClient.get(`/reports/${reportType}/`, { params });
    return response.data;
  },
  
  listReports: async () => {
    const response = await apiClient.get('/reports/');
    return response.data;
  },
};

export default apiClient;

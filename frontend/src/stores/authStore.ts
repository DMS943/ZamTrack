import { create } from 'zustand';

export interface User {
  id: string;
  email: string;
  name: string;
  role: 'admin' | 'operator' | 'driver';
}

interface AuthState {
  user: User | null;
  token: string | null;
  redirected: boolean;
  logout: () => void;
  setUser: (user: User | null) => void;
  isAuthenticated: boolean;
}

const STORAGE_KEY = 'zamtrack_token';

// Safely get token from localStorage
function getStoredToken(): string | null {
  if (typeof window === 'undefined') {
    return null;
  }
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    console.warn('localStorage is not available');
    return null;
  }
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: getStoredToken(),
  redirected: false,
  
  logout: () => {
    if (typeof window !== 'undefined') {
      try {
        localStorage.removeItem(STORAGE_KEY);
      } catch {
        console.warn('Failed to remove token from localStorage');
      }
    }
    set({ user: null, token: null, redirected: false });
  },
  
  setUser: (user: User | null) => {
    set({ user });
  },
  
  get isAuthenticated() {
    return get().token !== null;
  },
}));

// Helper function to set token and user (called by API client after successful login)
export const setAuthToken = (token: string | null, user?: User | null) => {
  if (token) {
    if (typeof window !== 'undefined') {
      try {
        localStorage.setItem(STORAGE_KEY, token);
      } catch {
        console.error('Failed to save token to localStorage');
      }
    }
    useAuthStore.setState({ token, redirected: false });
  } else {
    if (typeof window !== 'undefined') {
      try {
        localStorage.removeItem(STORAGE_KEY);
      } catch {
        console.warn('Failed to remove token from localStorage');
      }
    }
    useAuthStore.setState({ token: null, user: null, redirected: false });
  }
  if (user !== undefined) {
    useAuthStore.setState({ user });
  }
};

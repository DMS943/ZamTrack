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
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  setUser: (user: User | null) => void;
  isAuthenticated: boolean;
}

const STORAGE_KEY = 'zamtrack_token';

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: localStorage.getItem(STORAGE_KEY),
  
  login: async (email: string, password: string) => {
    // This will be called by the API client after successful authentication
    // The token and user will be set via setToken and setUser
    throw new Error('Use API client login function');
  },
  
  logout: () => {
    localStorage.removeItem(STORAGE_KEY);
    set({ user: null, token: null });
  },
  
  setUser: (user: User | null) => {
    set({ user });
  },
  
  get isAuthenticated() {
    return get().token !== null;
  },
}));

// Helper function to set token and user (called by API client)
export const setAuthToken = (token: string | null, user?: User | null) => {
  if (token) {
    localStorage.setItem(STORAGE_KEY, token);
    useAuthStore.setState({ token });
  } else {
    localStorage.removeItem(STORAGE_KEY);
    useAuthStore.setState({ token: null, user: null });
  }
  if (user !== undefined) {
    useAuthStore.setState({ user });
  }
};

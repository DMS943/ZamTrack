import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { useAuthStore, setAuthToken, User } from './authStore';

// Mock localStorage
const localStorageMock = (() => {
  let store: Record<string, string> = {};
  return {
    getItem: (key: string) => store[key] || null,
    setItem: (key: string, value: string) => {
      store[key] = value.toString();
    },
    removeItem: (key: string) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    },
  };
})();

Object.defineProperty(window, 'localStorage', {
  value: localStorageMock,
});

describe('authStore', () => {
  beforeEach(() => {
    localStorage.clear();
    useAuthStore.setState({ user: null, token: null });
  });

  afterEach(() => {
    localStorage.clear();
  });

  describe('initial state', () => {
    it('should initialize with null user and token', () => {
      const store = useAuthStore.getState();
      expect(store.user).toBeNull();
      expect(store.token).toBeNull();
    });

    it('should not be authenticated initially', () => {
      const store = useAuthStore.getState();
      expect(store.isAuthenticated).toBe(false);
    });

    it('should have redirected flag as false initially', () => {
      const store = useAuthStore.getState();
      expect(store.redirected).toBe(false);
    });
  });

  describe('setAuthToken', () => {
    it('should set token and save to localStorage', () => {
      const token = 'test_token_123';
      setAuthToken(token);

      const store = useAuthStore.getState();
      expect(store.token).toBe(token);
      expect(localStorage.getItem('zamtrack_token')).toBe(token);
    });

    it('should set token and user', () => {
      const token = 'test_token_123';
      const user: User = {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'admin',
      };

      setAuthToken(token, user);

      const store = useAuthStore.getState();
      expect(store.token).toBe(token);
      expect(store.user).toEqual(user);
    });

    it('should update isAuthenticated to true when token is set', () => {
      setAuthToken('test_token_123');

      const store = useAuthStore.getState();
      expect(store.isAuthenticated).toBe(true);
    });

    it('should reset redirected flag when token is set', () => {
      useAuthStore.setState({ redirected: true });
      expect(useAuthStore.getState().redirected).toBe(true);

      setAuthToken('test_token_123');

      const store = useAuthStore.getState();
      expect(store.redirected).toBe(false);
    });

    it('should clear token and user when token is null', () => {
      // First set a token
      setAuthToken('test_token_123', {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'admin',
      });

      // Then clear it
      setAuthToken(null);

      const store = useAuthStore.getState();
      expect(store.token).toBeNull();
      expect(store.user).toBeNull();
      expect(localStorage.getItem('zamtrack_token')).toBeNull();
    });

    it('should update isAuthenticated to false when token is cleared', () => {
      setAuthToken('test_token_123');
      expect(useAuthStore.getState().isAuthenticated).toBe(true);

      setAuthToken(null);
      expect(useAuthStore.getState().isAuthenticated).toBe(false);
    });

    it('should reset redirected flag when token is cleared', () => {
      setAuthToken('test_token_123');
      useAuthStore.setState({ redirected: true });

      setAuthToken(null);

      const store = useAuthStore.getState();
      expect(store.redirected).toBe(false);
    });
  });

  describe('logout', () => {
    it('should clear token and user', () => {
      setAuthToken('test_token_123', {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'admin',
      });

      const store = useAuthStore.getState();
      store.logout();

      const newStore = useAuthStore.getState();
      expect(newStore.token).toBeNull();
      expect(newStore.user).toBeNull();
    });

    it('should remove token from localStorage', () => {
      setAuthToken('test_token_123');
      expect(localStorage.getItem('zamtrack_token')).toBe('test_token_123');

      const store = useAuthStore.getState();
      store.logout();

      expect(localStorage.getItem('zamtrack_token')).toBeNull();
    });

    it('should set isAuthenticated to false', () => {
      setAuthToken('test_token_123');
      expect(useAuthStore.getState().isAuthenticated).toBe(true);

      const store = useAuthStore.getState();
      store.logout();

      expect(useAuthStore.getState().isAuthenticated).toBe(false);
    });

    it('should reset redirected flag on logout', () => {
      setAuthToken('test_token_123');
      useAuthStore.setState({ redirected: true });

      const store = useAuthStore.getState();
      store.logout();

      expect(useAuthStore.getState().redirected).toBe(false);
    });
  });

  describe('setUser', () => {
    it('should update user without changing token', () => {
      const token = 'test_token_123';
      setAuthToken(token);

      const user: User = {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'operator',
      };

      const store = useAuthStore.getState();
      store.setUser(user);

      const newStore = useAuthStore.getState();
      expect(newStore.user).toEqual(user);
      expect(newStore.token).toBe(token);
    });

    it('should clear user by passing null', () => {
      setAuthToken('test_token_123', {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'admin',
      });

      const store = useAuthStore.getState();
      store.setUser(null);

      const newStore = useAuthStore.getState();
      expect(newStore.user).toBeNull();
      expect(newStore.token).toBe('test_token_123');
    });
  });

  describe('reactivity', () => {
    it('should notify subscribers when token changes', () => {
      const callback = vi.fn();
      const unsubscribe = useAuthStore.subscribe(
        (state) => state.isAuthenticated,
        callback
      );

      setAuthToken('test_token_123');
      expect(callback).toHaveBeenCalledWith(true, false);

      setAuthToken(null);
      expect(callback).toHaveBeenCalledWith(false, true);

      unsubscribe();
    });
  });

  describe('localStorage persistence', () => {
    it('should handle localStorage errors gracefully', () => {
      const spy = vi.spyOn(console, 'error').mockImplementation(() => {});
      
      const originalSetItem = localStorage.setItem;
      localStorage.setItem = vi.fn(() => {
        throw new Error('QuotaExceededError');
      });

      setAuthToken('test_token_123');

      const store = useAuthStore.getState();
      expect(store.token).toBe('test_token_123');

      localStorage.setItem = originalSetItem;
      spy.mockRestore();
    });

    it('should not access localStorage when window is undefined (SSR)', () => {
      const originalWindow = global.window;
      // @ts-ignore
      delete global.window;

      // This should not throw even without window
      const result = useAuthStore.getState();
      expect(result).toBeDefined();

      global.window = originalWindow;
    });
  });
}););

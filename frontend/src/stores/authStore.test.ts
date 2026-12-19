import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { useAuthStore, setAuthToken } from './authStore';

describe('authStore', () => {
  beforeEach(() => {
    // Clear store state before each test
    useAuthStore.setState({
      user: null,
      token: null,
      redirected: false,
    });
    // Mock localStorage
    vi.stubGlobal('localStorage', {
      getItem: vi.fn(() => null),
      setItem: vi.fn(),
      removeItem: vi.fn(),
      clear: vi.fn(),
    });
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('should initialize with null user and token', () => {
    expect(useAuthStore.getState().user).toBeNull();
    expect(useAuthStore.getState().token).toBeNull();
  });

  it('should logout and clear state', () => {
    useAuthStore.setState({
      user: {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'operator',
      },
      token: 'test-token',
    });

    useAuthStore.getState().logout();

    expect(useAuthStore.getState().user).toBeNull();
    expect(useAuthStore.getState().token).toBeNull();
    expect(useAuthStore.getState().redirected).toBe(false);
  });

  it('should set user', () => {
    const testUser = {
      id: '1',
      email: 'test@example.com',
      name: 'Test User',
      role: 'driver' as const,
    };

    useAuthStore.getState().setUser(testUser);

    expect(useAuthStore.getState().user).toEqual(testUser);
  });

  it('should return true for isAuthenticated when token exists', () => {
    useAuthStore.setState({ token: 'test-token' });

    expect(useAuthStore.getState().isAuthenticated).toBe(true);
  });

  it('should return false for isAuthenticated when token is null', () => {
    useAuthStore.setState({ token: null });

    expect(useAuthStore.getState().isAuthenticated).toBe(false);
  });

  it('should set auth token and user via setAuthToken helper', () => {
    const testUser = {
      id: '1',
      email: 'test@example.com',
      name: 'Test User',
      role: 'admin' as const,
    };

    setAuthToken('new-token', testUser);

    expect(useAuthStore.getState().token).toBe('new-token');
    expect(useAuthStore.getState().user).toEqual(testUser);
    expect(useAuthStore.getState().redirected).toBe(false);
  });

  it('should clear auth when setAuthToken is called with null', () => {
    useAuthStore.setState({
      token: 'old-token',
      user: {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'operator',
      },
    });

    setAuthToken(null);

    expect(useAuthStore.getState().token).toBeNull();
    expect(useAuthStore.getState().user).toBeNull();
  });

  it('should save token to localStorage when setting auth token', () => {
    const mockSetItem = vi.fn();
    vi.stubGlobal('localStorage', {
      getItem: vi.fn(() => null),
      setItem: mockSetItem,
      removeItem: vi.fn(),
      clear: vi.fn(),
    });

    setAuthToken('test-token');

    expect(mockSetItem).toHaveBeenCalledWith('zamtrack_token', 'test-token');
  });

  it('should remove token from localStorage on logout', () => {
    const mockRemoveItem = vi.fn();
    vi.stubGlobal('localStorage', {
      getItem: vi.fn(() => null),
      setItem: vi.fn(),
      removeItem: mockRemoveItem,
      clear: vi.fn(),
    });

    useAuthStore.setState({ token: 'test-token' });
    useAuthStore.getState().logout();

    expect(mockRemoveItem).toHaveBeenCalledWith('zamtrack_token');
  });
});

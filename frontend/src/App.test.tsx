import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { useAuthStore } from '@store/authStore';
import App from './App';

// Mock the auth store
vi.mock('@store/authStore', () => ({
  useAuthStore: vi.fn(),
}));

// Mock lazy-loaded page components
vi.mock('./pages/Dashboard', () => ({
  Dashboard: () => <div>Dashboard Page</div>,
}));

vi.mock('./pages/Shipments', () => ({
  Shipments: () => <div>Shipments Page</div>,
}));

vi.mock('./pages/ShipmentDetail', () => ({
  ShipmentDetail: () => <div>ShipmentDetail Page</div>,
}));

vi.mock('./pages/Deliveries', () => ({
  Deliveries: () => <div>Deliveries Page</div>,
}));

vi.mock('./pages/Account', () => ({
  Account: () => <div>Account Page</div>,
}));

// Mock auth pages
vi.mock('./pages/auth/Login', () => ({
  Login: () => <div>Login Page</div>,
}));

vi.mock('./pages/auth/Register', () => ({
  Register: () => <div>Register Page</div>,
}));

describe('App Routing', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('should redirect unauthenticated users from protected routes to login', async () => {
    // Mock unauthenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: false,
      token: null,
      redirected: false,
    });

    render(<App />);

    // When trying to access dashboard, should redirect to login
    window.history.pushState({}, 'Dashboard', '/dashboard');
    
    // The app should show loading fallback briefly then redirect
    await waitFor(() => {
      expect(screen.queryByText('Dashboard Page')).not.toBeInTheDocument();
    }, { timeout: 1000 });
  });

  it('should allow authenticated users to access protected routes', async () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
      redirected: false,
    });

    render(<App />);

    window.history.pushState({}, 'Dashboard', '/dashboard');

    // Should eventually show the dashboard
    await waitFor(() => {
      expect(screen.getByText('Dashboard Page')).toBeInTheDocument();
    }, { timeout: 2000 });
  });

  it('should show loading fallback while lazy-loading page components', async () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
      redirected: false,
    });

    render(<App />);

    window.history.pushState({}, 'Shipments', '/shipments');

    // Loading fallback should appear
    expect(screen.getByText('Loading...')).toBeInTheDocument();

    // Then it should load the actual page
    await waitFor(() => {
      expect(screen.getByText('Shipments Page')).toBeInTheDocument();
    }, { timeout: 2000 });
  });

  it('should redirect authenticated users from login to dashboard', async () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
      redirected: false,
    });

    render(<App />);

    window.history.pushState({}, 'Login', '/login');

    // Should redirect away from login since user is authenticated
    await waitFor(() => {
      expect(screen.queryByText('Login Page')).not.toBeInTheDocument();
    }, { timeout: 1000 });
  });

  it('should allow unauthenticated users to access login page', async () => {
    // Mock unauthenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: false,
      token: null,
      redirected: false,
    });

    render(<App />);

    window.history.pushState({}, 'Login', '/login');

    // Should show login page
    await waitFor(() => {
      expect(screen.getByText('Login Page')).toBeInTheDocument();
    }, { timeout: 1000 });
  });

  it('should allow unauthenticated users to access register page', async () => {
    // Mock unauthenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: false,
      token: null,
      redirected: false,
    });

    render(<App />);

    window.history.pushState({}, 'Register', '/register');

    // Should show register page
    await waitFor(() => {
      expect(screen.getByText('Register Page')).toBeInTheDocument();
    }, { timeout: 1000 });
  });

  it('should handle all protected routes with lazy loading', async () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
      redirected: false,
    });

    const { rerender } = render(<App />);

    const protectedRoutes = [
      { path: '/shipments', text: 'Shipments Page' },
      { path: '/deliveries', text: 'Deliveries Page' },
      { path: '/account', text: 'Account Page' },
    ];

    for (const route of protectedRoutes) {
      window.history.pushState({}, route.path, route.path);
      rerender(<App />);

      await waitFor(() => {
        expect(screen.getByText(route.text)).toBeInTheDocument();
      }, { timeout: 2000 });
    }
  });

  it('should redirect root path to dashboard for authenticated users', async () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
      redirected: false,
    });

    render(<App />);

    window.history.pushState({}, 'Home', '/');

    // Should redirect to dashboard
    await waitFor(() => {
      expect(screen.getByText('Dashboard Page')).toBeInTheDocument();
    }, { timeout: 2000 });
  });

  it('should catch invalid routes and redirect to dashboard', async () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
      redirected: false,
    });

    render(<App />);

    window.history.pushState({}, 'Invalid', '/nonexistent-route');

    // Should redirect to dashboard via catch-all route
    await waitFor(() => {
      expect(screen.getByText('Dashboard Page')).toBeInTheDocument();
    }, { timeout: 2000 });
  });
});

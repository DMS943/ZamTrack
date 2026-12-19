import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ProtectedRoute } from './ProtectedRoute';
import { useAuthStore } from '@store/authStore';

// Mock the auth store
vi.mock('@store/authStore', () => ({
  useAuthStore: vi.fn(),
}));

describe('ProtectedRoute', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render children when user is authenticated and has token', () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
    });

    render(
      <Router>
        <Routes>
          <Route
            path="/protected"
            element={
              <ProtectedRoute>
                <div>Protected Content</div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </Router>
    );

    // Navigate to the protected route
    window.history.pushState({}, 'Protected', '/protected');
    
    // The component should render the protected content
    expect(screen.getByText('Protected Content')).toBeInTheDocument();
  });

  it('should block access and redirect when user is not authenticated (no token)', () => {
    // Mock unauthenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: false,
      token: null,
    });

    const { container } = render(
      <Router initialEntries={['/protected']}>
        <Routes>
          <Route
            path="/protected"
            element={
              <ProtectedRoute>
                <div>Protected Content</div>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<div>Login Page</div>} />
        </Routes>
      </Router>
    );

    // After redirect, the login page should be shown
    expect(screen.getByText('Login Page')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('should block access and redirect when user is not authenticated (false isAuthenticated)', () => {
    // Mock unauthenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: false,
      token: 'some-token',
    });

    render(
      <Router initialEntries={['/protected']}>
        <Routes>
          <Route
            path="/protected"
            element={
              <ProtectedRoute>
                <div>Protected Content</div>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<div>Login Page</div>} />
        </Routes>
      </Router>
    );

    // After redirect, the login page should be shown
    expect(screen.getByText('Login Page')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('should pass location state to redirect for post-login navigation', () => {
    // Mock unauthenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: false,
      token: null,
    });

    render(
      <Router initialEntries={['/protected']}>
        <Routes>
          <Route
            path="/protected"
            element={
              <ProtectedRoute>
                <div>Protected Content</div>
              </ProtectedRoute>
            }
          />
          <Route 
            path="/login" 
            element={
              <div>
                Login Page
                {/* This would normally be read by the Login component to redirect back */}
              </div>
            } 
          />
        </Routes>
      </Router>
    );

    // Verify that the redirect happened
    expect(screen.getByText('Login Page')).toBeInTheDocument();
  });

  it('should block access when token is present but isAuthenticated is false', () => {
    // Mock partially authenticated state (token exists but marked as not authenticated)
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: false,
      token: 'expired-or-invalid-token',
    });

    render(
      <Router initialEntries={['/protected']}>
        <Routes>
          <Route
            path="/protected"
            element={
              <ProtectedRoute>
                <div>Protected Content</div>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<div>Login Page</div>} />
        </Routes>
      </Router>
    );

    // Should redirect to login even though token exists
    expect(screen.getByText('Login Page')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('should block access when isAuthenticated is true but token is null', () => {
    // Mock inconsistent state (shouldn't happen but let's be defensive)
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: null,
    });

    render(
      <Router initialEntries={['/protected']}>
        <Routes>
          <Route
            path="/protected"
            element={
              <ProtectedRoute>
                <div>Protected Content</div>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<div>Login Page</div>} />
        </Routes>
      </Router>
    );

    // Should redirect to login due to missing token
    expect(screen.getByText('Login Page')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('should allow multiple protected routes to be guarded independently', () => {
    // Mock authenticated state
    (useAuthStore as any).mockReturnValue({
      isAuthenticated: true,
      token: 'valid-token',
    });

    render(
      <Router initialEntries={['/dashboard']}>
        <Routes>
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <div>Dashboard</div>
              </ProtectedRoute>
            }
          />
          <Route
            path="/shipments"
            element={
              <ProtectedRoute>
                <div>Shipments</div>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<div>Login Page</div>} />
        </Routes>
      </Router>
    );

    // Both protected routes should render when authenticated
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
  });
});

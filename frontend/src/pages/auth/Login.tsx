import React, { useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Card, CardBody, CardHeader } from '../../components/Card';
import { Button } from '../../components/Button';
import { Input } from '../../components/Input';
import { Alert } from '../../components/Alert';
import { useForm, useInput, useFormSubmit } from '../../hooks';
import { validateEmail, validatePassword } from '../../utils/validation';
import { useAuthStore } from '../../stores/authStore';
import { authApi } from '../../api/apiClient';
import { errorToMessage } from '../../utils/apiErrors';

interface LoginFormData {
  email: string;
  password: string;
}

interface LocationState {
  from?: { pathname: string };
}

export const Login: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const redirected = useAuthStore((state) => state.redirected);

  // Redirect if already logged in
  useEffect(() => {
    if (isAuthenticated && !redirected) {
      useAuthStore.setState({ redirected: true });
      navigate('/dashboard');
    }
  }, [isAuthenticated, redirected, navigate]);

  const form = useForm<LoginFormData>({
    initialValues: {
      email: '',
      password: '',
    },
  });

  const emailInput = useInput(form, 'email');
  const passwordInput = useInput(form, 'password');

  const handleLoginSubmit = async (values: LoginFormData) => {
    // Validate fields
    const emailError = validateEmail(values.email);
    const passwordError = validatePassword(values.password);

    if (emailError || passwordError) {
      form.setErrors({
        email: emailError || undefined,
        password: passwordError || undefined,
      });
      throw new Error('Please fix the errors below');
    }

    // Call login via API client
    await authApi.login(values.email, values.password);
    
    // Redirect to intended destination or dashboard
    const state = location.state as LocationState | null;
    const from = state?.from?.pathname;
    navigate(from || '/dashboard');
  };

  const { isLoading, error, handleSubmit, clearError } = useFormSubmit({
    form,
    onSubmit: handleLoginSubmit,
    onError: (err) => errorToMessage(err),
  });

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <h1 className="text-2xl font-bold text-gray-900">Sign In</h1>
          <p className="text-gray-600 text-sm mt-1">Welcome back to ZAMtrack</p>
        </CardHeader>
        <CardBody>
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <Alert variant="error" dismissible onDismiss={clearError}>
                {error}
              </Alert>
            )}

            <Input
              {...emailInput}
              label="Email Address"
              type="email"
              placeholder="you@example.com"
              required
              autoComplete="email"
              autoFocus
            />

            <Input
              {...passwordInput}
              label="Password"
              type="password"
              placeholder="••••••••"
              required
              autoComplete="current-password"
            />

            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <input
                  id="remember-me"
                  name="remember-me"
                  type="checkbox"
                  className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                />
                <label htmlFor="remember-me" className="ml-2 block text-sm text-gray-700">
                  Remember me
                </label>
              </div>
              <a href="/auth/forgot-password" className="text-sm text-blue-600 hover:text-blue-700">
                Forgot Password?
              </a>
            </div>

            <Button type="submit" disabled={isLoading} loading={isLoading} className="w-full">
              Sign In
            </Button>
          </form>

          <div className="mt-6 text-center">
            <p className="text-gray-600 text-sm">
              Don't have an account?{' '}
              <a href="/auth/register" className="text-blue-600 hover:text-blue-700 font-medium">
                Sign up
              </a>
            </p>
          </div>
        </CardBody>
      </Card>
    </div>
  );
};

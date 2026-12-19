import React, { useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardBody, CardHeader } from '../../components/Card';
import { Button } from '../../components/Button';
import { Input } from '../../components/Input';
import { Alert } from '../../components/Alert';
import { useForm, useInput, useFormSubmit } from '../../hooks';
import {
  validateEmail,
  validatePassword,
  validateConfirmPassword,
  validateRequired,
  getPasswordStrength,
} from '../../utils/validation';

interface RegisterFormData {
  email: string;
  name: string;
  password: string;
  confirmPassword: string;
}

export const Register: React.FC = () => {
  const navigate = useNavigate();

  const form = useForm<RegisterFormData>({
    initialValues: {
      email: '',
      name: '',
      password: '',
      confirmPassword: '',
    },
  });

  const emailInput = useInput(form, 'email');
  const nameInput = useInput(form, 'name');
  const passwordInput = useInput(form, 'password');
  const confirmPasswordInput = useInput(form, 'confirmPassword');

  // Calculate password strength
  const passwordStrength = useMemo(
    () => getPasswordStrength(form.fields.password),
    [form.fields.password]
  );

  const passwordStrengthColor = {
    weak: 'bg-red-500',
    medium: 'bg-yellow-500',
    strong: 'bg-green-500',
  };

  const handleRegisterSubmit = async (values: RegisterFormData) => {
    // Validate all fields
    const errors: Partial<Record<keyof RegisterFormData, string>> = {};

    const emailError = validateEmail(values.email);
    if (emailError) errors.email = emailError;

    const nameError = validateRequired(values.name, 'Name');
    if (nameError) errors.name = nameError;

    const passwordError = validatePassword(values.password);
    if (passwordError) errors.password = passwordError;

    const confirmPasswordError = validateConfirmPassword(values.password, values.confirmPassword);
    if (confirmPasswordError) errors.confirmPassword = confirmPasswordError;

    if (Object.keys(errors).length > 0) {
      form.setErrors(errors);
      throw new Error('Please fix the errors below');
    }

    // Call register API
    try {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: values.email,
          name: values.name,
          password: values.password,
        }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.message || 'Registration failed');
      }

      navigate('/auth/login?registered=true');
    } catch (error) {
      throw error;
    }
  };

  const { isLoading, error, handleSubmit, clearError } = useFormSubmit({
    form,
    onSubmit: handleRegisterSubmit,
  });

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <h1 className="text-2xl font-bold text-gray-900">Create Account</h1>
          <p className="text-gray-600 text-sm mt-1">Join ZAMtrack today</p>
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
              {...nameInput}
              label="Full Name"
              type="text"
              placeholder="John Doe"
              required
              autoComplete="name"
            />

            <div>
              <Input
                {...passwordInput}
                label="Password"
                type="password"
                placeholder="••••••••"
                required
                autoComplete="new-password"
                helperText="At least 8 characters with uppercase, lowercase, and number"
              />
              {form.fields.password && (
                <div className="mt-2">
                  <div className="flex items-center gap-2 text-xs text-gray-600 mb-1">
                    <span>Strength:</span>
                    <div className="flex gap-1">
                      <div className={`h-1 w-6 rounded ${passwordStrength !== 'weak' ? passwordStrengthColor[passwordStrength] : 'bg-gray-200'}`} />
                      <div className={`h-1 w-6 rounded ${passwordStrength === 'strong' ? 'bg-green-500' : 'bg-gray-200'}`} />
                    </div>
                    <span className="capitalize">{passwordStrength}</span>
                  </div>
                </div>
              )}
            </div>

            <Input
              {...confirmPasswordInput}
              label="Confirm Password"
              type="password"
              placeholder="••••••••"
              required
              autoComplete="new-password"
            />

            <Button type="submit" disabled={isLoading} loading={isLoading} className="w-full">
              Create Account
            </Button>
          </form>

          <div className="mt-6 text-center">
            <p className="text-gray-600 text-sm">
              Already have an account?{' '}
              <a href="/auth/login" className="text-blue-600 hover:text-blue-700 font-medium">
                Sign in
              </a>
            </p>
          </div>
        </CardBody>
      </Card>
    </div>
  );
};

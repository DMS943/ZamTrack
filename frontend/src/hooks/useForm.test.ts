import { describe, it, expect } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useForm } from './useForm';

describe('useForm Hook', () => {
  it('should initialize with correct state', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { email: '', password: '' },
      })
    );

    expect(result.current.fields).toEqual({ email: '', password: '' });
    expect(result.current.errors).toEqual({});
    expect(result.current.touched).toEqual({});
    expect(result.current.isDirty).toBe(false);
  });

  it('should set field value', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { email: '', password: '' },
      })
    );

    act(() => {
      result.current.setFieldValue('email', 'test@example.com');
    });

    expect(result.current.fields.email).toBe('test@example.com');
    expect(result.current.isDirty).toBe(true);
  });

  it('should set field error', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { email: '' },
      })
    );

    act(() => {
      result.current.setFieldError('email', 'Invalid email');
    });

    expect(result.current.errors.email).toBe('Invalid email');
  });

  it('should set field touched', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { email: '' },
      })
    );

    act(() => {
      result.current.setFieldTouched('email', true);
    });

    expect(result.current.touched.email).toBe(true);
  });

  it('should reset form to initial values', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { email: '', password: '' },
      })
    );

    act(() => {
      result.current.setFieldValue('email', 'test@example.com');
      result.current.setFieldError('password', 'Required');
      result.current.setFieldTouched('email', true);
    });

    expect(result.current.isDirty).toBe(true);

    act(() => {
      result.current.resetForm();
    });

    expect(result.current.fields).toEqual({ email: '', password: '' });
    expect(result.current.errors).toEqual({});
    expect(result.current.touched).toEqual({});
    expect(result.current.isDirty).toBe(false);
  });

  it('should clear error when setting field value', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { email: '' },
      })
    );

    act(() => {
      result.current.setFieldError('email', 'Invalid email');
    });

    expect(result.current.errors.email).toBeDefined();

    act(() => {
      result.current.setFieldValue('email', 'valid@example.com');
    });

    expect(result.current.errors.email).toBeUndefined();
  });

  it('should set multiple errors at once', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { email: '', password: '' },
      })
    );

    act(() => {
      result.current.setErrors({
        email: 'Invalid email',
        password: 'Password too short',
      });
    });

    expect(result.current.errors.email).toBe('Invalid email');
    expect(result.current.errors.password).toBe('Password too short');
  });

  it('should track form dirty state', () => {
    const { result } = renderHook(() =>
      useForm({
        initialValues: { username: '', email: '' },
      })
    );

    expect(result.current.isDirty).toBe(false);

    act(() => {
      result.current.setFieldValue('username', 'john');
    });

    expect(result.current.isDirty).toBe(true);
  });
});

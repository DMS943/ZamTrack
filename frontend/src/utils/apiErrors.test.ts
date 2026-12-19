import { describe, it, expect } from 'vitest';
import axios, { AxiosError } from 'axios';
import { errorToMessage } from './apiErrors';

describe('errorToMessage', () => {
  describe('with AxiosError response', () => {
    it('should extract message from API response', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 400,
        statusText: 'Bad Request',
        data: { message: 'Email is required' },
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Email is required');
    });

    it('should extract error field from API response', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 422,
        statusText: 'Unprocessable Entity',
        data: { error: 'Validation failed' },
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Validation failed');
    });

    it('should use status code message as fallback', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 400,
        statusText: 'Bad Request',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Invalid request. Please check your input.');
    });

    it('should handle 401 status code', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 401,
        statusText: 'Unauthorized',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Unauthorized. Please log in again.');
    });

    it('should handle 403 status code', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 403,
        statusText: 'Forbidden',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Forbidden. You do not have permission to access this resource.');
    });

    it('should handle 404 status code', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 404,
        statusText: 'Not Found',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('The requested resource was not found.');
    });

    it('should handle 409 status code', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 409,
        statusText: 'Conflict',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Conflict. The resource already exists.');
    });

    it('should handle 422 status code', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 422,
        statusText: 'Unprocessable Entity',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Validation failed. Please check your input.');
    });

    it('should handle 500 status code', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 500,
        statusText: 'Internal Server Error',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Server error. Please try again later.');
    });

    it('should handle 503 status code', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 503,
        statusText: 'Service Unavailable',
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Service unavailable. Please try again later.');
    });

    it('should handle unknown status codes', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 418,
        statusText: "I'm a teapot",
        data: {},
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toContain("I'm a teapot");
    });
  });

  describe('with AxiosError request but no response', () => {
    it('should handle network errors', () => {
      const error = new AxiosError('Network Error');
      error.request = new XMLHttpRequest();
      error.response = undefined;

      const message = errorToMessage(error);
      expect(message).toBe('No response from server. Please check your connection.');
    });
  });

  describe('with standard Error', () => {
    it('should extract message from Error object', () => {
      const error = new Error('Something went wrong');

      const message = errorToMessage(error);
      expect(message).toBe('Something went wrong');
    });
  });

  describe('with string error', () => {
    it('should return string as-is', () => {
      const error = 'Custom error message';

      const message = errorToMessage(error);
      expect(message).toBe('Custom error message');
    });
  });

  describe('with unknown error type', () => {
    it('should return fallback message for unknown types', () => {
      const error = { some: 'object' };

      const message = errorToMessage(error);
      expect(message).toBe('An unexpected error occurred. Please try again.');
    });

    it('should return fallback message for null', () => {
      const message = errorToMessage(null);
      expect(message).toBe('An unexpected error occurred. Please try again.');
    });

    it('should return fallback message for undefined', () => {
      const message = errorToMessage(undefined);
      expect(message).toBe('An unexpected error occurred. Please try again.');
    });
  });

  describe('edge cases', () => {
    it('should handle AxiosError with message field in response', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 400,
        statusText: 'Bad Request',
        data: { message: 'User already exists' },
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('User already exists');
    });

    it('should prioritize message over error field', () => {
      const error = new AxiosError('Request failed');
      error.response = {
        status: 400,
        statusText: 'Bad Request',
        data: { message: 'Email is invalid', error: 'Validation error' },
        headers: {},
        config: {} as any,
      };

      const message = errorToMessage(error);
      expect(message).toBe('Email is invalid');
    });
  });
});

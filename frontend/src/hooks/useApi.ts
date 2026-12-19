import { useState, useEffect, useCallback } from 'react';
import { AxiosError } from 'axios';
import { apiClient } from '@api/apiClient';

interface UseApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

/**
 * Custom hook for making API calls with loading/error/data state
 * @param endpoint - API endpoint (relative to base URL)
 * @param method - HTTP method (default: GET)
 * @param data - Request body data (for POST/PATCH requests)
 * @param dependencies - Dependency array for useEffect
 */
export function useApi<T = any>(
  endpoint: string | null,
  method: 'GET' | 'POST' | 'PATCH' | 'DELETE' = 'GET',
  data?: Record<string, any>,
  dependencies: any[] = []
): UseApiState<T> & { refetch: () => Promise<void> } {
  const [state, setState] = useState<UseApiState<T>>({
    data: null,
    loading: true,
    error: null,
  });

  const fetchData = useCallback(async () => {
    if (!endpoint) {
      setState({
        data: null,
        loading: false,
        error: null,
      });
      return;
    }

    try {
      setState((prev) => ({ ...prev, loading: true, error: null }));

      let response;
      switch (method.toUpperCase()) {
        case 'POST':
          response = await apiClient.post(endpoint, data);
          break;
        case 'PATCH':
          response = await apiClient.patch(endpoint, data);
          break;
        case 'DELETE':
          response = await apiClient.delete(endpoint);
          break;
        case 'GET':
        default:
          response = await apiClient.get(endpoint);
          break;
      }

      setState({
        data: response.data,
        loading: false,
        error: null,
      });
    } catch (err) {
      const error = err as AxiosError;
      const errorMessage =
        (error.response?.data as any)?.detail ||
        error.message ||
        'An error occurred';

      setState({
        data: null,
        loading: false,
        error: errorMessage,
      });
    }
  }, [endpoint, method, data]);

  useEffect(() => {
    if (endpoint) {
      fetchData();
    }
  }, [endpoint, method, ...dependencies]);

  return {
    ...state,
    refetch: fetchData,
  };
}

export default useApi;

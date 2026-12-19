import axios, { AxiosError } from 'axios';

export interface ApiErrorResponse {
  message?: string;
  error?: string;
  details?: Record<string, any>;
}

/**
 * Convert API errors to user-friendly messages
 */
export const errorToMessage = (error: unknown): string => {
  // Handle Axios errors
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiErrorResponse>;
    
    // Handle response errors
    if (axiosError.response) {
      const data = axiosError.response.data;
      
      if (typeof data === 'object' && data !== null) {
        // Try to get message from API response
        if ('message' in data && typeof data.message === 'string') {
          return data.message;
        }
        if ('error' in data && typeof data.error === 'string') {
          return data.error;
        }
      }
      
      // Handle HTTP status codes
      switch (axiosError.response.status) {
        case 400:
          return 'Invalid request. Please check your input.';
        case 401:
          return 'Unauthorized. Please log in again.';
        case 403:
          return 'Forbidden. You do not have permission to access this resource.';
        case 404:
          return 'The requested resource was not found.';
        case 409:
          return 'Conflict. The resource already exists.';
        case 422:
          return 'Validation failed. Please check your input.';
        case 500:
          return 'Server error. Please try again later.';
        case 503:
          return 'Service unavailable. Please try again later.';
        default:
          return `Error: ${axiosError.response.statusText || 'Unknown error'}`;
      }
    }
    
    // Handle request errors (no response from server)
    if (axiosError.request && !axiosError.response) {
      return 'No response from server. Please check your connection.';
    }
    
    // Handle other axios errors
    if (axiosError.message) {
      return axiosError.message;
    }
  }
  
  // Handle standard Error objects
  if (error instanceof Error) {
    return error.message;
  }
  
  // Handle string errors
  if (typeof error === 'string') {
    return error;
  }
  
  // Fallback for unknown errors
  return 'An unexpected error occurred. Please try again.';
};

import { useState, useCallback } from 'react';
import { UseFormReturn } from './useForm';

export interface UseFormSubmitOptions<T> {
  form: UseFormReturn<T>;
  onSubmit: (values: T) => Promise<void> | void;
  onSuccess?: () => void;
}

export interface UseFormSubmitReturn {
  isLoading: boolean;
  error: string | null;
  handleSubmit: (e: React.FormEvent<HTMLFormElement>) => Promise<void>;
  clearError: () => void;
}

export function useFormSubmit<T extends Record<string, any>>({
  form,
  onSubmit,
  onSuccess,
}: UseFormSubmitOptions<T>): UseFormSubmitReturn {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = useCallback(
    async (e: React.FormEvent<HTMLFormElement>) => {
      e.preventDefault();
      setError(null);
      setIsLoading(true);

      try {
        await onSubmit(form.fields);
        onSuccess?.();
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'An error occurred';
        setError(errorMessage);
      } finally {
        setIsLoading(false);
      }
    },
    [form.fields, onSubmit, onSuccess]
  );

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    isLoading,
    error,
    handleSubmit,
    clearError,
  };
}

import { useCallback, useMemo } from 'react';
import { UseFormReturn } from './useForm';

export interface UseInputReturn {
  value: any;
  onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => void;
  onBlur: (e: React.FocusEvent<HTMLInputElement | HTMLTextAreaElement>) => void;
  error?: string;
  touched?: boolean;
}

export function useInput<T extends Record<string, any>>(
  form: UseFormReturn<T>,
  field: keyof T
): UseInputReturn {
  const value = form.fields[field];
  const error = form.errors[field];
  const touched = form.touched[field];

  const onChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
      form.setFieldValue(field, e.target.value);
    },
    [form, field]
  );

  const onBlur = useCallback(
    (e: React.FocusEvent<HTMLInputElement | HTMLTextAreaElement>) => {
      form.setFieldTouched(field, true);
    },
    [form, field]
  );

  return useMemo(
    () => ({
      value,
      onChange,
      onBlur,
      error: touched ? error : undefined,
      touched,
    }),
    [value, onChange, onBlur, error, touched]
  );
}

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { useDebounce } from './useDebounce';

describe('useDebounce', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('should return initial value immediately', () => {
    const { result } = renderHook(() => useDebounce('test', 500));
    expect(result.current).toBe('test');
  });

  it('should debounce value changes', () => {
    const { result, rerender } = renderHook(
      ({ value, delay }) => useDebounce(value, delay),
      {
        initialProps: { value: 'initial', delay: 500 },
      }
    );

    expect(result.current).toBe('initial');

    rerender({ value: 'updated', delay: 500 });
    expect(result.current).toBe('initial');

    vi.advanceTimersByTime(500);
    expect(result.current).toBe('updated');
  });

  it('should use default delay of 500ms', () => {
    const { result, rerender } = renderHook(({ value }) => useDebounce(value), {
      initialProps: { value: 'initial' },
    });

    rerender({ value: 'updated' });
    expect(result.current).toBe('initial');

    vi.advanceTimersByTime(500);
    expect(result.current).toBe('updated');
  });

  it('should use custom delay', () => {
    const { result, rerender } = renderHook(
      ({ value, delay }) => useDebounce(value, delay),
      {
        initialProps: { value: 'initial', delay: 1000 },
      }
    );

    rerender({ value: 'updated', delay: 1000 });
    expect(result.current).toBe('initial');

    vi.advanceTimersByTime(500);
    expect(result.current).toBe('initial');

    vi.advanceTimersByTime(500);
    expect(result.current).toBe('updated');
  });

  it('should cancel previous timeout on rapid changes', () => {
    const { result, rerender } = renderHook(
      ({ value, delay }) => useDebounce(value, delay),
      {
        initialProps: { value: 'first', delay: 500 },
      }
    );

    rerender({ value: 'second', delay: 500 });
    vi.advanceTimersByTime(250);

    rerender({ value: 'third', delay: 500 });
    vi.advanceTimersByTime(250);

    expect(result.current).toBe('first');

    vi.advanceTimersByTime(250);
    expect(result.current).toBe('third');
  });

  it('should handle multiple value changes', () => {
    const { result, rerender } = renderHook(
      ({ value, delay }) => useDebounce(value, delay),
      {
        initialProps: { value: 'a', delay: 500 },
      }
    );

    rerender({ value: 'ab', delay: 500 });
    rerender({ value: 'abc', delay: 500 });
    rerender({ value: 'abcd', delay: 500 });

    expect(result.current).toBe('a');

    vi.advanceTimersByTime(500);
    expect(result.current).toBe('abcd');
  });

  it('should work with different data types', () => {
    const { result, rerender } = renderHook(
      ({ value, delay }) => useDebounce(value, delay),
      {
        initialProps: { value: { count: 0 }, delay: 500 },
      }
    );

    expect(result.current).toEqual({ count: 0 });

    const newObject = { count: 1 };
    rerender({ value: newObject, delay: 500 });

    expect(result.current).toEqual({ count: 0 });

    vi.advanceTimersByTime(500);
    expect(result.current).toEqual({ count: 1 });
  });
});

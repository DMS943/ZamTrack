import '@testing-library/jest-dom/vitest';
import { expect } from 'vitest';

declare global {
  namespace Vi {
    interface Matchers<R> {
      toBeInTheDocument(): R;
      toBeDisabled(): R;
      toHaveAttribute(name: string, value?: string): R;
      toHaveClass(...names: string[]): R;
    }
  }
}

export {};

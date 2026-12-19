import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Input } from './Input';

describe('Input Component', () => {
  it('should render input field', () => {
    render(<Input type="text" placeholder="Enter text" />);
    expect(screen.getByPlaceholderText('Enter text')).toBeInTheDocument();
  });

  it('should render with label', () => {
    render(<Input label="Email" type="email" />);
    expect(screen.getByLabelText('Email')).toBeInTheDocument();
  });

  it('should handle onChange event', () => {
    const handleChange = vi.fn();
    render(<Input type="text" onChange={handleChange} />);

    const input = screen.getByRole('textbox') as HTMLInputElement;
    input.value = 'test';
    input.dispatchEvent(new Event('change', { bubbles: true }));

    expect(handleChange).toHaveBeenCalled();
  });

  it('should display error message', () => {
    render(<Input label="Username" error="Username is required" />);
    expect(screen.getByText('Username is required')).toBeInTheDocument();
  });

  it('should set aria-invalid when error exists', () => {
    render(<Input type="text" error="Error message" />);
    const input = screen.getByRole('textbox');
    expect(input).toHaveAttribute('aria-invalid', 'true');
  });

  it('should be disabled when disabled prop is true', () => {
    render(<Input type="text" disabled />);
    const input = screen.getByRole('textbox') as HTMLInputElement;
    expect(input).toBeDisabled();
  });

  it('should show required asterisk when required', () => {
    render(<Input label="Required Field" required />);
    const requiredAsterisk = screen.getByText('*');
    expect(requiredAsterisk).toBeInTheDocument();
  });

  it('should display helper text', () => {
    render(<Input label="Password" helperText="Min 8 characters" />);
    expect(screen.getByText('Min 8 characters')).toBeInTheDocument();
  });

  it('should not show helper text when error exists', () => {
    render(
      <Input
        label="Field"
        error="Error"
        helperText="Helper text"
      />
    );
    expect(screen.queryByText('Helper text')).not.toBeInTheDocument();
  });

  it('should support different input types', () => {
    const { rerender } = render(<Input type="email" />);
    expect(screen.getByRole('textbox')).toHaveAttribute('type', 'email');

    rerender(<Input type="password" />);
    expect(screen.getByRole('textbox')).toHaveAttribute('type', 'password');
  });

  it('should set aria-describedby for accessibility', () => {
    render(<Input type="text" label="Field" error="Error message" id="test-input" />);
    expect(screen.getByRole('textbox')).toHaveAttribute(
      'aria-describedby',
      'test-input-error'
    );
  });
});

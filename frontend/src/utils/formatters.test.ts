import { describe, it, expect } from 'vitest';
import {
  formatDate,
  formatDateTime,
  formatPhone,
  formatCurrency,
  getStatusColor,
  formatStatus,
  truncateText,
} from './formatters';

describe('Formatters', () => {
  describe('formatDate', () => {
    it('should format date string correctly', () => {
      const result = formatDate('2024-01-15T00:00:00Z');
      expect(result).toBe('Jan 15, 2024');
    });

    it('should format Date object correctly', () => {
      const date = new Date('2024-01-15T00:00:00Z');
      const result = formatDate(date);
      expect(result).toMatch(/Jan 15, 2024/);
    });

    it('should return empty string for null or undefined', () => {
      expect(formatDate(null)).toBe('');
      expect(formatDate(undefined)).toBe('');
    });

    it('should return empty string for invalid date', () => {
      expect(formatDate('invalid')).toBe('');
    });
  });

  describe('formatDateTime', () => {
    it('should format date and time correctly', () => {
      const result = formatDateTime('2024-01-15T14:30:00Z');
      expect(result).toContain('Jan 15, 2024');
      expect(result).toContain('2:30 PM');
    });

    it('should return empty string for null or undefined', () => {
      expect(formatDateTime(null)).toBe('');
      expect(formatDateTime(undefined)).toBe('');
    });
  });

  describe('formatPhone', () => {
    it('should format +260 Zambian numbers correctly', () => {
      const result = formatPhone('+260123456789');
      expect(result).toBe('+260 123 456 789');
    });

    it('should format 0 prefix Zambian numbers correctly', () => {
      const result = formatPhone('0123456789');
      expect(result).toBe('0123 456 789');
    });

    it('should handle spaces in input', () => {
      const result = formatPhone('+260 123 456 789');
      expect(result).toBe('+260 123 456 789');
    });

    it('should return original if format not recognized', () => {
      const result = formatPhone('123456789');
      expect(result).toBe('123456789');
    });

    it('should return empty string for null or undefined', () => {
      expect(formatPhone('')).toBe('');
    });
  });

  describe('formatCurrency', () => {
    it('should format currency with ZMW', () => {
      const result = formatCurrency(1000);
      expect(result).toContain('1,000.00');
      expect(result).toContain('ZMW');
    });

    it('should handle string numbers', () => {
      const result = formatCurrency('500.50');
      expect(result).toContain('500.50');
    });

    it('should handle decimals', () => {
      const result = formatCurrency(99.99);
      expect(result).toContain('99.99');
    });

    it('should return empty string for null, undefined, or empty', () => {
      expect(formatCurrency(null)).toBe('');
      expect(formatCurrency(undefined)).toBe('');
      expect(formatCurrency('')).toBe('');
    });

    it('should return empty string for invalid numbers', () => {
      expect(formatCurrency('invalid')).toBe('');
    });

    it('should support different currencies', () => {
      const result = formatCurrency(100, 'USD');
      expect(result).toContain('USD');
    });
  });

  describe('getStatusColor', () => {
    it('should return correct colors for pending status', () => {
      const colors = getStatusColor('pending');
      expect(colors.bg).toBe('bg-orange-50');
      expect(colors.text).toBe('text-orange-700');
      expect(colors.badge).toBe('bg-orange-100 text-orange-800');
    });

    it('should return correct colors for in_transit status', () => {
      const colors = getStatusColor('in_transit');
      expect(colors.bg).toBe('bg-blue-50');
      expect(colors.text).toBe('text-blue-700');
      expect(colors.badge).toBe('bg-blue-100 text-blue-800');
    });

    it('should return correct colors for delivered status', () => {
      const colors = getStatusColor('delivered');
      expect(colors.bg).toBe('bg-green-50');
      expect(colors.text).toBe('text-green-700');
      expect(colors.badge).toBe('bg-green-100 text-green-800');
    });

    it('should return correct colors for failed status', () => {
      const colors = getStatusColor('failed');
      expect(colors.bg).toBe('bg-red-50');
      expect(colors.text).toBe('text-red-700');
      expect(colors.badge).toBe('bg-red-100 text-red-800');
    });

    it('should be case-insensitive', () => {
      const colors1 = getStatusColor('PENDING');
      const colors2 = getStatusColor('pending');
      expect(colors1).toEqual(colors2);
    });

    it('should return gray colors for unknown status', () => {
      const colors = getStatusColor('unknown');
      expect(colors.bg).toBe('bg-gray-50');
      expect(colors.text).toBe('text-gray-700');
      expect(colors.badge).toBe('bg-gray-100 text-gray-800');
    });
  });

  describe('formatStatus', () => {
    it('should format status with underscores', () => {
      expect(formatStatus('in_transit')).toBe('In Transit');
      expect(formatStatus('in_progress')).toBe('In Progress');
    });

    it('should capitalize single word', () => {
      expect(formatStatus('pending')).toBe('Pending');
      expect(formatStatus('delivered')).toBe('Delivered');
    });

    it('should return empty string for empty input', () => {
      expect(formatStatus('')).toBe('');
    });
  });

  describe('truncateText', () => {
    it('should truncate text longer than max length', () => {
      const text = 'This is a very long text that should be truncated';
      const result = truncateText(text, 20);
      expect(result).toBe('This is a very long ...');
      expect(result.length).toBe(23); // 20 + '...'
    });

    it('should not truncate text shorter than max length', () => {
      const text = 'Short text';
      const result = truncateText(text, 20);
      expect(result).toBe('Short text');
    });

    it('should use default max length of 100', () => {
      const text = 'a'.repeat(150);
      const result = truncateText(text);
      expect(result.length).toBe(103); // 100 + '...'
    });

    it('should return empty string for empty input', () => {
      expect(truncateText('')).toBe('');
    });
  });
});

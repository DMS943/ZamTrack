import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { exportToCSV, exportChartAsPNG, exportChartAsSVG } from './export';

describe('export utilities', () => {
  let mockLink: HTMLAnchorElement;
  let appendSpy: any;
  let removeSpy: any;

  beforeEach(() => {
    // Mock URL.createObjectURL
    global.URL.createObjectURL = vi.fn(() => 'blob:mock-url');
    global.URL.revokeObjectURL = vi.fn();

    // Mock document methods
    mockLink = document.createElement('a');
    mockLink.click = vi.fn();
    
    appendSpy = vi.spyOn(document.body, 'appendChild').mockImplementation(() => mockLink);
    removeSpy = vi.spyOn(document.body, 'removeChild').mockImplementation(() => mockLink);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe('exportToCSV', () => {
    it('should export data to CSV format', () => {
      const data = [
        { name: 'John', email: 'john@example.com', status: 'active' },
        { name: 'Jane', email: 'jane@example.com', status: 'inactive' },
      ];

      vi.spyOn(document, 'createElement').mockReturnValue(mockLink);

      exportToCSV(data, 'test-report');

      expect(appendSpy).toHaveBeenCalled();
      expect(mockLink.click).toHaveBeenCalled();
      expect(removeSpy).toHaveBeenCalled();
    });

    it('should handle CSV with quoted fields', () => {
      const data = [
        { name: 'John "Johnny" Doe', email: 'john@example.com' },
      ];

      vi.spyOn(document, 'createElement').mockReturnValue(mockLink);

      exportToCSV(data, 'test-report');

      expect(appendSpy).toHaveBeenCalled();
    });

    it('should handle null and undefined values', () => {
      const data = [
        { name: 'John', email: null, phone: undefined },
      ];

      vi.spyOn(document, 'createElement').mockReturnValue(mockLink);

      exportToCSV(data as any, 'test-report');

      expect(appendSpy).toHaveBeenCalled();
    });

    it('should warn if data is empty', () => {
      const warnSpy = vi.spyOn(console, 'warn');

      exportToCSV([], 'test-report');

      expect(warnSpy).toHaveBeenCalledWith('No data to export');
    });
  });

  describe('exportChartAsPNG', () => {
    it('should export canvas as PNG', () => {
      const canvas = document.createElement('canvas');
      canvas.toDataURL = vi.fn(() => 'data:image/png;base64,mock');

      vi.spyOn(document, 'createElement').mockReturnValue(mockLink);

      exportChartAsPNG(canvas, 'chart');

      expect(appendSpy).toHaveBeenCalled();
      expect(mockLink.click).toHaveBeenCalled();
      expect(removeSpy).toHaveBeenCalled();
    });

    it('should warn if canvas is null', () => {
      const warnSpy = vi.spyOn(console, 'warn');

      exportChartAsPNG(null as any, 'chart');

      expect(warnSpy).toHaveBeenCalledWith('No canvas element provided');
    });
  });

  describe('exportChartAsSVG', () => {
    it('should export SVG element', () => {
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');

      vi.spyOn(document, 'createElement').mockReturnValue(mockLink);

      exportChartAsSVG(svg, 'chart');

      expect(appendSpy).toHaveBeenCalled();
      expect(mockLink.click).toHaveBeenCalled();
      expect(removeSpy).toHaveBeenCalled();
    });

    it('should warn if SVG is null', () => {
      const warnSpy = vi.spyOn(console, 'warn');

      exportChartAsSVG(null as any, 'chart');

      expect(warnSpy).toHaveBeenCalledWith('No SVG element provided');
    });
  });
});

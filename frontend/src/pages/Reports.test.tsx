import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { Reports } from './Reports';
import * as apiClient from '@api/apiClient';

vi.mock('@api/apiClient', () => ({
  reportsApi: {
    getReport: vi.fn(),
    listReports: vi.fn(),
  },
  default: {},
}));

describe('Reports Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render reports page', () => {
    render(<Reports />);
    
    expect(screen.getByText('Reports')).toBeInTheDocument();
    expect(screen.getByText('Report Type')).toBeInTheDocument();
    expect(screen.getByText('Start Date')).toBeInTheDocument();
    expect(screen.getByText('End Date')).toBeInTheDocument();
  });

  it('should render all report type options', () => {
    render(<Reports />);
    
    const selectElement = screen.getByDisplayValue('daily_summary');
    expect(selectElement).toBeInTheDocument();
  });

  it('should handle report generation', async () => {
    const mockData = {
      title: 'Daily Summary Report',
      date_range: {
        start: '2024-01-01',
        end: '2024-01-31',
      },
      data: [
        { date: '2024-01-01', shipments: 10, delivered: 8 },
        { date: '2024-01-02', shipments: 15, delivered: 12 },
      ],
      summary: {
        total_shipments: 100,
        delivered: 85,
      },
    };

    vi.mocked(apiClient.reportsApi.getReport).mockResolvedValue(mockData);

    render(<Reports />);
    
    const generateButton = screen.getByRole('button', { name: /Generate/i });
    fireEvent.click(generateButton);

    await waitFor(() => {
      expect(screen.getByText('Daily Summary Report')).toBeInTheDocument();
    });
  });

  it('should validate date range', async () => {
    render(<Reports />);
    
    const startDateInput = screen.getByDisplayValue(/2024/);
    const endDateInput = screen.getAllByDisplayValue(/2024/)[1];
    const generateButton = screen.getByRole('button', { name: /Generate/i });

    // Set end date before start date
    fireEvent.change(startDateInput, { target: { value: '2024-02-01' } });
    fireEvent.change(endDateInput, { target: { value: '2024-01-01' } });
    fireEvent.click(generateButton);

    await waitFor(() => {
      expect(screen.getByText(/Start date must be before end date/i)).toBeInTheDocument();
    });
  });

  it('should handle API errors', async () => {
    vi.mocked(apiClient.reportsApi.getReport).mockRejectedValue(
      new Error('API Error')
    );

    render(<Reports />);
    
    const generateButton = screen.getByRole('button', { name: /Generate/i });
    fireEvent.click(generateButton);

    await waitFor(() => {
      expect(screen.getByText(/Failed to generate report/i)).toBeInTheDocument();
    });
  });

  it('should change report type', () => {
    render(<Reports />);
    
    const selectElement = screen.getByDisplayValue('daily_summary') as HTMLSelectElement;
    
    fireEvent.change(selectElement, { target: { value: 'weekly_performance' } });
    
    expect(selectElement.value).toBe('weekly_performance');
  });

  it('should change date range', () => {
    render(<Reports />);
    
    const dateInputs = screen.getAllByRole('textbox', { hidden: true });
    const startDateInput = dateInputs[0] as HTMLInputElement;
    
    fireEvent.change(startDateInput, { target: { value: '2024-01-15' } });
    
    expect(startDateInput.value).toBe('2024-01-15');
  });

  it('should display report data in table', async () => {
    const mockData = {
      title: 'Test Report',
      date_range: {
        start: '2024-01-01',
        end: '2024-01-31',
      },
      data: [
        { date: '2024-01-01', shipments: 10, delivered: 8 },
      ],
    };

    vi.mocked(apiClient.reportsApi.getReport).mockResolvedValue(mockData);

    render(<Reports />);
    
    const generateButton = screen.getByRole('button', { name: /Generate/i });
    fireEvent.click(generateButton);

    await waitFor(() => {
      expect(screen.getByRole('table')).toBeInTheDocument();
    });
  });

  it('should show export buttons after report generation', async () => {
    const mockData = {
      title: 'Test Report',
      date_range: {
        start: '2024-01-01',
        end: '2024-01-31',
      },
      data: [
        { date: '2024-01-01', shipments: 10 },
      ],
    };

    vi.mocked(apiClient.reportsApi.getReport).mockResolvedValue(mockData);

    render(<Reports />);
    
    const generateButton = screen.getByRole('button', { name: /Generate/i });
    fireEvent.click(generateButton);

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Export CSV/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Export PDF/i })).toBeInTheDocument();
    });
  });

  it('should handle empty report data', async () => {
    const mockData = {
      title: 'Empty Report',
      date_range: {
        start: '2024-01-01',
        end: '2024-01-31',
      },
      data: [],
    };

    vi.mocked(apiClient.reportsApi.getReport).mockResolvedValue(mockData);

    render(<Reports />);
    
    const generateButton = screen.getByRole('button', { name: /Generate/i });
    fireEvent.click(generateButton);

    await waitFor(() => {
      expect(screen.getByText(/No data available for this report/i)).toBeInTheDocument();
    });
  });
});

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import { Shipments } from './Shipments';
import * as apiClient from '@api/apiClient';

// Mock the API
vi.mock('@api/apiClient', () => ({
  shipmentsApi: {
    list: vi.fn(),
  },
}));

// Mock the stores
vi.mock('@store/shipmentsStore', () => ({
  useShipmentsStore: vi.fn((selector) =>
    selector({
      filters: { status: '', search: '', page: 1, limit: 10 },
      setFilters: vi.fn(),
    })
  ),
}));

describe('Shipments Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render shipments table with data', async () => {
    const mockShipments = [
      {
        id: '1',
        trackingNumber: 'SHP-001',
        destination: 'Lusaka',
        status: 'in_transit',
        createdAt: '2024-01-01T00:00:00Z',
      },
      {
        id: '2',
        trackingNumber: 'SHP-002',
        destination: 'Livingstone',
        status: 'delivered',
        createdAt: '2024-01-02T00:00:00Z',
      },
    ];

    vi.mocked(apiClient.shipmentsApi.list).mockResolvedValue(mockShipments);

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('SHP-001')).toBeInTheDocument();
      expect(screen.getByText('SHP-002')).toBeInTheDocument();
    });

    expect(screen.getByText('Lusaka')).toBeInTheDocument();
    expect(screen.getByText('Livingstone')).toBeInTheDocument();
  });

  it('should display loading state initially', () => {
    vi.mocked(apiClient.shipmentsApi.list).mockImplementation(
      () => new Promise(() => {}) // Never resolves
    );

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    expect(screen.getByText('Loading shipments...')).toBeInTheDocument();
  });

  it('should display error message on API failure', async () => {
    vi.mocked(apiClient.shipmentsApi.list).mockRejectedValue(
      new Error('Network error')
    );

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/Network error/)).toBeInTheDocument();
    });
  });

  it('should filter shipments by status', async () => {
    const mockShipments = [
      {
        id: '1',
        trackingNumber: 'SHP-001',
        destination: 'Lusaka',
        status: 'pending',
        createdAt: '2024-01-01T00:00:00Z',
      },
    ];

    vi.mocked(apiClient.shipmentsApi.list).mockResolvedValue(mockShipments);

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    const statusSelect = screen.getByDisplayValue('All Status') as HTMLSelectElement;
    
    await userEvent.selectOptions(statusSelect, 'pending');

    await waitFor(() => {
      expect(apiClient.shipmentsApi.list).toHaveBeenCalledWith(
        expect.objectContaining({
          status: 'pending',
        })
      );
    });
  });

  it('should search shipments by tracking number', async () => {
    const mockShipments = [
      {
        id: '1',
        trackingNumber: 'SHP-123',
        destination: 'Lusaka',
        status: 'in_transit',
        createdAt: '2024-01-01T00:00:00Z',
      },
    ];

    vi.mocked(apiClient.shipmentsApi.list).mockResolvedValue(mockShipments);

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    const searchInput = screen.getByPlaceholderText('Search by tracking number...');
    
    await userEvent.type(searchInput, 'SHP-123');

    await waitFor(() => {
      expect(apiClient.shipmentsApi.list).toHaveBeenCalledWith(
        expect.objectContaining({
          search: 'SHP-123',
        })
      );
    });
  });

  it('should display empty state when no shipments found', async () => {
    vi.mocked(apiClient.shipmentsApi.list).mockResolvedValue([]);

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('No shipments found')).toBeInTheDocument();
    });
  });

  it('should navigate to create shipment page', async () => {
    vi.mocked(apiClient.shipmentsApi.list).mockResolvedValue([]);

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    const createButton = screen.getByRole('link', { name: /Create Shipment/i });
    expect(createButton).toHaveAttribute('href', '/shipments/new');
  });

  it('should paginate shipments', async () => {
    const mockShipments = Array.from({ length: 10 }, (_, i) => ({
      id: String(i + 1),
      trackingNumber: `SHP-${String(i + 1).padStart(3, '0')}`,
      destination: 'Lusaka',
      status: 'in_transit' as const,
      createdAt: '2024-01-01T00:00:00Z',
    }));

    vi.mocked(apiClient.shipmentsApi.list).mockResolvedValue(mockShipments);

    render(
      <BrowserRouter>
        <Shipments />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('SHP-001')).toBeInTheDocument();
    });

    const nextButton = screen.getByRole('button', { name: /Next/i });
    fireEvent.click(nextButton);

    await waitFor(() => {
      expect(apiClient.shipmentsApi.list).toHaveBeenCalledWith(
        expect.objectContaining({
          page: 2,
        })
      );
    });
  });
});

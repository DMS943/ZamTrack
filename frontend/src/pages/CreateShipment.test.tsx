import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import { CreateShipment } from './CreateShipment';
import * as apiClient from '@api/apiClient';

// Mock the API
vi.mock('@api/apiClient', () => ({
  shipmentsApi: {
    create: vi.fn(),
  },
}));

// Mock the stores
vi.mock('@store/authStore', () => ({
  useAuthStore: vi.fn((selector) =>
    selector({
      user: { name: 'Test User', role: 'admin' },
    })
  ),
}));

// Mock useNavigate
const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

describe('CreateShipment Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render create shipment form', () => {
    render(
      <BrowserRouter>
        <CreateShipment />
      </BrowserRouter>
    );

    expect(screen.getByText('Create Shipment')).toBeInTheDocument();
    expect(screen.getByLabelText(/Recipient Name/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Recipient Phone/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Origin City/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Destination City/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Description/)).toBeInTheDocument();
  });

  it('should validate required fields', async () => {
    render(
      <BrowserRouter>
        <CreateShipment />
      </BrowserRouter>
    );

    const submitButton = screen.getByRole('button', { name: /Create Shipment/i });
    await userEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText('Recipient name is required')).toBeInTheDocument();
      expect(screen.getByText('Recipient phone is required')).toBeInTheDocument();
      expect(screen.getByText('Origin city is required')).toBeInTheDocument();
      expect(screen.getByText('Destination city is required')).toBeInTheDocument();
      expect(screen.getByText('Description is required')).toBeInTheDocument();
    });
  });

  it('should validate Zambian phone number format', async () => {
    render(
      <BrowserRouter>
        <CreateShipment />
      </BrowserRouter>
    );

    const nameInput = screen.getByLabelText(/Recipient Name/);
    const phoneInput = screen.getByLabelText(/Recipient Phone/);

    await userEvent.type(nameInput, 'John Doe');
    await userEvent.type(phoneInput, '1234567890'); // Invalid format

    const submitButton = screen.getByRole('button', { name: /Create Shipment/i });
    await userEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/Invalid Zambian phone number format/)).toBeInTheDocument();
    });
  });

  it('should accept valid Zambian phone formats', async () => {
    vi.mocked(apiClient.shipmentsApi.create).mockResolvedValue({
      id: '123',
      trackingNumber: 'SHP-001',
    });

    render(
      <BrowserRouter>
        <CreateShipment />
      </BrowserRouter>
    );

    const nameInput = screen.getByLabelText(/Recipient Name/);
    const phoneInput = screen.getByLabelText(/Recipient Phone/);
    const originSelect = screen.getByLabelText(/Origin City/);
    const destSelect = screen.getByLabelText(/Destination City/);
    const descriptionInput = screen.getByLabelText(/Description/);

    await userEvent.type(nameInput, 'John Doe');
    await userEvent.type(phoneInput, '+260123456789');
    await userEvent.selectOptions(originSelect, 'Lusaka');
    await userEvent.selectOptions(destSelect, 'Livingstone');
    await userEvent.type(descriptionInput, 'Package for delivery');

    const submitButton = screen.getByRole('button', { name: /Create Shipment/i });
    await userEvent.click(submitButton);

    await waitFor(() => {
      expect(apiClient.shipmentsApi.create).toHaveBeenCalledWith(
        expect.objectContaining({
          recipientName: 'John Doe',
          recipientPhone: '+260123456789',
          origin: 'Lusaka',
          destination: 'Livingstone',
          description: 'Package for delivery',
        })
      );
    });
  });

  it('should validate origin and destination are different', async () => {
    render(
      <BrowserRouter>
        <CreateShipment />
      </BrowserRouter>
    );

    const nameInput = screen.getByLabelText(/Recipient Name/);
    const phoneInput = screen.getByLabelText(/Recipient Phone/);
    const originSelect = screen.getByLabelText(/Origin City/);
    const destSelect = screen.getByLabelText(/Destination City/);
    const descriptionInput = screen.getByLabelText(/Description/);

    await userEvent.type(nameInput, 'John Doe');
    await userEvent.type(phoneInput, '+260123456789');
    await userEvent.selectOptions(originSelect, 'Lusaka');
    await userEvent.selectOptions(destSelect, 'Lusaka');
    await userEvent.type(descriptionInput, 'Package for delivery');

    const submitButton = screen.getByRole('button', { name: /Create Shipment/i });
    await userEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText('Origin and destination must be different')).toBeInTheDocument();
    });
  });

  it('should submit form successfully', async () => {
    vi.mocked(apiClient.shipmentsApi.create).mockResolvedValue({
      id: '123',
      trackingNumber: 'SHP-001',
    });

    render(
      <BrowserRouter>
        <CreateShipment />
      </BrowserRouter>
    );

    const nameInput = screen.getByLabelText(/Recipient Name/);
    const phoneInput = screen.getByLabelText(/Recipient Phone/);
    const originSelect = screen.getByLabelText(/Origin City/);
    const destSelect = screen.getByLabelText(/Destination City/);
    const descriptionInput = screen.getByLabelText(/Description/);

    await userEvent.type(nameInput, 'John Doe');
    await userEvent.type(phoneInput, '+260123456789');
    await userEvent.selectOptions(originSelect, 'Lusaka');
    await userEvent.selectOptions(destSelect, 'Livingstone');
    await userEvent.type(descriptionInput, 'Package for delivery');

    const submitButton = screen.getByRole('button', { name: /Create Shipment/i });
    await userEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText('Shipment created successfully!')).toBeInTheDocument();
    });

    await waitFor(
      () => {
        expect(mockNavigate).toHaveBeenCalledWith('/shipments/123');
      },
      { timeout: 2000 }
    );
  });

  it('should handle API errors', async () => {
    vi.mocked(apiClient.shipmentsApi.create).mockRejectedValue(
      new Error('Server error')
    );

    render(
      <BrowserRouter>
        <CreateShipment />
      </BrowserRouter>
    );

    const nameInput = screen.getByLabelText(/Recipient Name/);
    const phoneInput = screen.getByLabelText(/Recipient Phone/);
    const originSelect = screen.getByLabelText(/Origin City/);
    const destSelect = screen.getByLabelText(/Destination City/);
    const descriptionInput = screen.getByLabelText(/Description/);

    await userEvent.type(nameInput, 'John Doe');
    await userEvent.type(phoneInput, '+260123456789');
    await userEvent.selectOptions(originSelect, 'Lusaka');
    await userEvent.selectOptions(destSelect, 'Livingstone');
    await userEvent.type(descriptionInput, 'Package for delivery');

    const submitButton = screen.getByRole('button', { name: /Create Shipment/i });
    await userEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/Server error/)).toBeInTheDocument();
    });
  });
});

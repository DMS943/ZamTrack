import { create } from 'zustand';

export interface Shipment {
  id: string;
  trackingNumber: string;
  origin: string;
  destination: string;
  status: 'pending' | 'in-transit' | 'delivered' | 'failed';
  createdAt: string;
  updatedAt: string;
}

export interface ShipmentFilters {
  status?: string;
  search?: string;
  page?: number;
  limit?: number;
}

interface ShipmentsState {
  shipments: Shipment[];
  filters: ShipmentFilters;
  selectedShipment: Shipment | null;
  setShipments: (shipments: Shipment[]) => void;
  setFilters: (filters: ShipmentFilters) => void;
  selectShipment: (shipment: Shipment | null) => void;
}

export const useShipmentsStore = create<ShipmentsState>((set) => ({
  shipments: [],
  filters: { page: 1, limit: 20 },
  selectedShipment: null,
  
  setShipments: (shipments: Shipment[]) => {
    set({ shipments });
  },
  
  setFilters: (filters: ShipmentFilters) => {
    set({ filters });
  },
  
  selectShipment: (shipment: Shipment | null) => {
    set({ selectedShipment: shipment });
  },
}));

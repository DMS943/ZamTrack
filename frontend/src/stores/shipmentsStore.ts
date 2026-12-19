import { create } from 'zustand';
import { persist } from 'zustand/middleware';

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
  addShipment: (shipment: Shipment) => void;
  updateShipment: (shipment: Shipment) => void;
  removeShipment: (id: string) => void;
}

export const useShipmentsStore = create<ShipmentsState>()(
  persist(
    (set) => ({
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
      
      addShipment: (shipment: Shipment) => {
        set((state) => ({
          shipments: [shipment, ...state.shipments],
        }));
      },
      
      updateShipment: (shipment: Shipment) => {
        set((state) => ({
          shipments: state.shipments.map((s) => (s.id === shipment.id ? shipment : s)),
          selectedShipment:
            state.selectedShipment?.id === shipment.id ? shipment : state.selectedShipment,
        }));
      },
      
      removeShipment: (id: string) => {
        set((state) => ({
          shipments: state.shipments.filter((s) => s.id !== id),
          selectedShipment: state.selectedShipment?.id === id ? null : state.selectedShipment,
        }));
      },
    }),
    {
      name: 'shipments-store',
      partialize: (state) => ({
        filters: state.filters,
        // Don't persist the full shipments list, only filters for session continuity
      }),
    }
  )
);

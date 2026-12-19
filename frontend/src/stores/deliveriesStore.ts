import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface Delivery {
  id: string;
  shipmentId: string;
  driverId: string;
  status: 'assigned' | 'in-progress' | 'completed' | 'failed';
  assignedAt: string;
  completedAt?: string;
}

export interface Assignment {
  id: string;
  driverId: string;
  deliveryIds: string[];
  status: 'pending' | 'active' | 'completed';
}

interface DeliveriesState {
  deliveries: Delivery[];
  assignments: Assignment[];
  setDeliveries: (deliveries: Delivery[]) => void;
  setAssignments: (assignments: Assignment[]) => void;
}

export const useDeliveriesStore = create<DeliveriesState>()(
  persist(
    (set) => ({
      deliveries: [],
      assignments: [],
      
      setDeliveries: (deliveries: Delivery[]) => {
        set({ deliveries });
      },
      
      setAssignments: (assignments: Assignment[]) => {
        set({ assignments });
      },
    }),
    {
      name: 'deliveries-store',
      partialize: (state) => ({
        // Persist assignments to maintain session state
        assignments: state.assignments,
      }),
    }
  )
);

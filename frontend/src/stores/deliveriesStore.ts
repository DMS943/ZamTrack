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
  addDelivery: (delivery: Delivery) => void;
  updateDelivery: (delivery: Delivery) => void;
  removeDelivery: (id: string) => void;
  addAssignment: (assignment: Assignment) => void;
  updateAssignment: (assignment: Assignment) => void;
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
      
      addDelivery: (delivery: Delivery) => {
        set((state) => ({
          deliveries: [delivery, ...state.deliveries],
        }));
      },
      
      updateDelivery: (delivery: Delivery) => {
        set((state) => ({
          deliveries: state.deliveries.map((d) => (d.id === delivery.id ? delivery : d)),
        }));
      },
      
      removeDelivery: (id: string) => {
        set((state) => ({
          deliveries: state.deliveries.filter((d) => d.id !== id),
        }));
      },
      
      addAssignment: (assignment: Assignment) => {
        set((state) => ({
          assignments: [assignment, ...state.assignments],
        }));
      },
      
      updateAssignment: (assignment: Assignment) => {
        set((state) => ({
          assignments: state.assignments.map((a) => (a.id === assignment.id ? assignment : a)),
        }));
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

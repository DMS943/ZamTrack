import { create } from 'zustand';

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

export const useDeliveriesStore = create<DeliveriesState>((set) => ({
  deliveries: [],
  assignments: [],
  
  setDeliveries: (deliveries: Delivery[]) => {
    set({ deliveries });
  },
  
  setAssignments: (assignments: Assignment[]) => {
    set({ assignments });
  },
}));

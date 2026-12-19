import { create } from 'zustand';
import { subDays } from 'date-fns';

export interface DateRange {
  start: Date;
  end: Date;
}

interface FilterState {
  selectedDateRange: DateRange;
  selectedStatus: string[];
  selectedCity: string[];
  selectedCourier: string[];
  
  applyFilters: (filters: Partial<FilterState>) => void;
  resetFilters: () => void;
  updateFilter: (key: string, value: any) => void;
  setDateRange: (start: Date, end: Date) => void;
  setStatus: (status: string[]) => void;
  setCity: (city: string[]) => void;
  setCourier: (courier: string[]) => void;
}

const DEFAULT_DATE_RANGE: DateRange = {
  start: subDays(new Date(), 30),
  end: new Date(),
};

export const useFilterStore = create<FilterState>((set) => ({
  selectedDateRange: DEFAULT_DATE_RANGE,
  selectedStatus: [],
  selectedCity: [],
  selectedCourier: [],
  
  applyFilters: (filters: Partial<FilterState>) => {
    set((state) => ({
      ...state,
      ...filters,
    }));
  },
  
  resetFilters: () => {
    set({
      selectedDateRange: DEFAULT_DATE_RANGE,
      selectedStatus: [],
      selectedCity: [],
      selectedCourier: [],
    });
  },
  
  updateFilter: (key: string, value: any) => {
    set((state) => ({
      ...state,
      [key]: value,
    }));
  },
  
  setDateRange: (start: Date, end: Date) => {
    set({
      selectedDateRange: { start, end },
    });
  },
  
  setStatus: (status: string[]) => {
    set({ selectedStatus: status });
  },
  
  setCity: (city: string[]) => {
    set({ selectedCity: city });
  },
  
  setCourier: (courier: string[]) => {
    set({ selectedCourier: courier });
  },
}));

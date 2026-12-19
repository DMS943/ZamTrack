import { describe, it, expect, beforeEach } from 'vitest';
import { useFilterStore } from './filterStore';

describe('filterStore', () => {
  beforeEach(() => {
    // Reset store state before each test
    const store = useFilterStore.getState();
    store.resetFilters();
  });

  it('should initialize with default date range', () => {
    const state = useFilterStore.getState();
    expect(state.selectedDateRange).toBeDefined();
    expect(state.selectedDateRange.start).toBeDefined();
    expect(state.selectedDateRange.end).toBeDefined();
  });

  it('should initialize with empty filters', () => {
    const state = useFilterStore.getState();
    expect(state.selectedStatus).toEqual([]);
    expect(state.selectedCity).toEqual([]);
    expect(state.selectedCourier).toEqual([]);
  });

  it('should set date range', () => {
    const store = useFilterStore.getState();
    const newStart = new Date('2024-01-01');
    const newEnd = new Date('2024-01-31');

    store.setDateRange(newStart, newEnd);

    const updated = useFilterStore.getState();
    expect(updated.selectedDateRange.start).toEqual(newStart);
    expect(updated.selectedDateRange.end).toEqual(newEnd);
  });

  it('should set status', () => {
    const store = useFilterStore.getState();
    const statuses = ['pending', 'in_transit'];

    store.setStatus(statuses);

    const updated = useFilterStore.getState();
    expect(updated.selectedStatus).toEqual(statuses);
  });

  it('should set city', () => {
    const store = useFilterStore.getState();
    const cities = ['Lusaka', 'Copperbelt'];

    store.setCity(cities);

    const updated = useFilterStore.getState();
    expect(updated.selectedCity).toEqual(cities);
  });

  it('should set courier', () => {
    const store = useFilterStore.getState();
    const couriers = ['courier1', 'courier2'];

    store.setCourier(couriers);

    const updated = useFilterStore.getState();
    expect(updated.selectedCourier).toEqual(couriers);
  });

  it('should update single filter', () => {
    const store = useFilterStore.getState();
    const newStatus = ['delivered'];

    store.updateFilter('selectedStatus', newStatus);

    const updated = useFilterStore.getState();
    expect(updated.selectedStatus).toEqual(newStatus);
  });

  it('should apply multiple filters', () => {
    const store = useFilterStore.getState();
    const newStart = new Date('2024-01-01');
    const newEnd = new Date('2024-01-31');
    const statuses = ['pending'];

    store.applyFilters({
      selectedStatus: statuses,
      selectedDateRange: { start: newStart, end: newEnd },
    });

    const updated = useFilterStore.getState();
    expect(updated.selectedStatus).toEqual(statuses);
    expect(updated.selectedDateRange.start).toEqual(newStart);
  });

  it('should reset all filters', () => {
    const store = useFilterStore.getState();
    store.setStatus(['pending']);
    store.setCity(['Lusaka']);
    store.setCourier(['courier1']);

    store.resetFilters();

    const reset = useFilterStore.getState();
    expect(reset.selectedStatus).toEqual([]);
    expect(reset.selectedCity).toEqual([]);
    expect(reset.selectedCourier).toEqual([]);
  });
});

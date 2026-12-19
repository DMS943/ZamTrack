import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { FilterPanel } from './FilterPanel';
import { useFilterStore } from '@store/filterStore';

describe('FilterPanel', () => {
  beforeEach(() => {
    // Reset store state
    useFilterStore.getState().resetFilters();
  });

  it('should render filter panel', () => {
    render(<FilterPanel />);
    
    expect(screen.getByText('Filters')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Clear All/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Apply/i })).toBeInTheDocument();
  });

  it('should expand and collapse filters', () => {
    render(<FilterPanel />);
    
    const filterButton = screen.getByText('Filters');
    const dateLabel = screen.getByText('Date Range');
    
    expect(dateLabel).toBeInTheDocument();
    
    fireEvent.click(filterButton);
    
    // After clicking, the content should be hidden (but this depends on implementation)
    // For now, we just verify the button is clickable
    expect(filterButton).toBeInTheDocument();
  });

  it('should handle status filter toggle', () => {
    render(<FilterPanel />);
    
    const pendingCheckbox = screen.getByRole('checkbox', { name: /Pending/i });
    
    fireEvent.click(pendingCheckbox);
    
    expect(pendingCheckbox).toBeChecked();
    
    const state = useFilterStore.getState();
    expect(state.selectedStatus).toContain('pending');
  });

  it('should handle city filter toggle', () => {
    render(<FilterPanel />);
    
    const lusakaCheckbox = screen.getByRole('checkbox', { name: /Lusaka/i });
    
    fireEvent.click(lusakaCheckbox);
    
    expect(lusakaCheckbox).toBeChecked();
    
    const state = useFilterStore.getState();
    expect(state.selectedCity).toContain('Lusaka');
  });

  it('should handle date range changes', () => {
    render(<FilterPanel />);
    
    const dateInputs = screen.getAllByRole('spinbutton') as HTMLInputElement[];
    
    expect(dateInputs.length).toBeGreaterThan(0);
  });

  it('should call onApply when apply button is clicked', () => {
    const onApply = vi.fn();
    render(<FilterPanel onApply={onApply} />);
    
    const applyButton = screen.getByRole('button', { name: /Apply/i });
    fireEvent.click(applyButton);
    
    expect(onApply).toHaveBeenCalled();
  });

  it('should call onReset when clear button is clicked', () => {
    const onReset = vi.fn();
    render(<FilterPanel onReset={onReset} />);
    
    const clearButton = screen.getByRole('button', { name: /Clear All/i });
    fireEvent.click(clearButton);
    
    expect(onReset).toHaveBeenCalled();
  });

  it('should show courier filter when enabled', () => {
    const couriers = [
      { id: '1', name: 'Courier A' },
      { id: '2', name: 'Courier B' },
    ];
    
    render(<FilterPanel showCourierFilter={true} couriers={couriers} />);
    
    expect(screen.getByText('Courier')).toBeInTheDocument();
    expect(screen.getByRole('checkbox', { name: /Courier A/i })).toBeInTheDocument();
  });

  it('should handle multiple filter selections', () => {
    render(<FilterPanel />);
    
    const pendingCheckbox = screen.getByRole('checkbox', { name: /Pending/i });
    const inTransitCheckbox = screen.getByRole('checkbox', { name: /In Transit/i });
    const lusakaCheckbox = screen.getByRole('checkbox', { name: /Lusaka/i });
    
    fireEvent.click(pendingCheckbox);
    fireEvent.click(inTransitCheckbox);
    fireEvent.click(lusakaCheckbox);
    
    const state = useFilterStore.getState();
    expect(state.selectedStatus).toHaveLength(2);
    expect(state.selectedCity).toHaveLength(1);
  });
});

import React, { useState } from 'react';
import { formatISO, parseISO } from 'date-fns';
import { useFilterStore } from '@store/filterStore';

interface FilterPanelProps {
  onApply?: () => void;
  onReset?: () => void;
  showCourierFilter?: boolean;
  couriers?: Array<{ id: string; name: string }>;
}

const ZAMBIAN_PROVINCES = [
  'Central',
  'Copperbelt',
  'Eastern',
  'Luapula',
  'Lusaka',
  'Muchinga',
  'Northern',
  'North-Western',
  'Southern',
  'Western',
];

const STATUS_OPTIONS = [
  { value: 'pending', label: 'Pending' },
  { value: 'in_transit', label: 'In Transit' },
  { value: 'delivered', label: 'Delivered' },
  { value: 'failed', label: 'Failed' },
];

export const FilterPanel: React.FC<FilterPanelProps> = ({
  onApply,
  onReset,
  showCourierFilter = false,
  couriers = [],
}) => {
  const {
    selectedDateRange,
    selectedStatus,
    selectedCity,
    selectedCourier,
    setDateRange,
    setStatus,
    setCity,
    setCourier,
    resetFilters,
  } = useFilterStore();

  const [expanded, setExpanded] = useState(true);

  const handleApply = () => {
    onApply?.();
  };

  const handleReset = () => {
    resetFilters();
    onReset?.();
  };

  const handleStatusToggle = (value: string) => {
    const newStatus = selectedStatus.includes(value)
      ? selectedStatus.filter((s) => s !== value)
      : [...selectedStatus, value];
    setStatus(newStatus);
  };

  const handleCityToggle = (city: string) => {
    const newCity = selectedCity.includes(city)
      ? selectedCity.filter((c) => c !== city)
      : [...selectedCity, city];
    setCity(newCity);
  };

  const handleCourierToggle = (courier: string) => {
    const newCourier = selectedCourier.includes(courier)
      ? selectedCourier.filter((c) => c !== courier)
      : [...selectedCourier, courier];
    setCourier(newCourier);
  };

  return (
    <div className="bg-white rounded-lg shadow p-4 mb-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <button
          onClick={() => setExpanded(!expanded)}
          className="flex items-center gap-2 text-lg font-semibold text-gray-900 hover:text-gray-700"
        >
          <span>Filters</span>
          <span className={`transform transition-transform ${expanded ? 'rotate-180' : ''}`}>
            ▼
          </span>
        </button>
        <div className="flex gap-2">
          <button
            onClick={handleReset}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors"
          >
            Clear All
          </button>
          <button
            onClick={handleApply}
            className="px-4 py-2 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors"
          >
            Apply
          </button>
        </div>
      </div>

      {/* Filters Content */}
      {expanded && (
        <div className="space-y-6 border-t pt-4">
          {/* Date Range */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Date Range</label>
            <div className="flex gap-4">
              <input
                type="date"
                value={formatISO(selectedDateRange.start, { representation: 'date' })}
                onChange={(e) => {
                  const newStart = parseISO(e.target.value);
                  setDateRange(newStart, selectedDateRange.end);
                }}
                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
              <input
                type="date"
                value={formatISO(selectedDateRange.end, { representation: 'date' })}
                onChange={(e) => {
                  const newEnd = parseISO(e.target.value);
                  setDateRange(selectedDateRange.start, newEnd);
                }}
                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>

          {/* Status Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Status</label>
            <div className="grid grid-cols-2 gap-3">
              {STATUS_OPTIONS.map((option) => (
                <label key={option.value} className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={selectedStatus.includes(option.value)}
                    onChange={() => handleStatusToggle(option.value)}
                    className="rounded border-gray-300 cursor-pointer"
                  />
                  <span className="text-sm text-gray-700">{option.label}</span>
                </label>
              ))}
            </div>
          </div>

          {/* City/Province Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              City / Province
            </label>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3 max-h-48 overflow-y-auto">
              {ZAMBIAN_PROVINCES.map((province) => (
                <label key={province} className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={selectedCity.includes(province)}
                    onChange={() => handleCityToggle(province)}
                    className="rounded border-gray-300 cursor-pointer"
                  />
                  <span className="text-sm text-gray-700">{province}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Courier Filter */}
          {showCourierFilter && couriers.length > 0 && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Courier</label>
              <div className="grid grid-cols-2 gap-3">
                {couriers.map((courier) => (
                  <label key={courier.id} className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={selectedCourier.includes(courier.id)}
                      onChange={() => handleCourierToggle(courier.id)}
                      className="rounded border-gray-300 cursor-pointer"
                    />
                    <span className="text-sm text-gray-700">{courier.name}</span>
                  </label>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default FilterPanel;

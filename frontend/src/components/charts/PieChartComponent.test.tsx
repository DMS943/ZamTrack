import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { PieChartComponent } from './PieChartComponent';

describe('PieChartComponent', () => {
  const mockData = [
    { name: 'Delivered', value: 50 },
    { name: 'In Transit', value: 30 },
    { name: 'Pending', value: 20 },
  ];

  it('should render pie chart component', () => {
    render(<PieChartComponent data={mockData} title="Status Distribution" />);
    
    expect(screen.getByText('Status Distribution')).toBeInTheDocument();
  });

  it('should render without title', () => {
    const { container } = render(<PieChartComponent data={mockData} />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should show export button when enabled', () => {
    render(<PieChartComponent data={mockData} title="Test" showExport={true} />);
    
    expect(screen.getByRole('button', { name: /Export/i })).toBeInTheDocument();
  });

  it('should hide export button when disabled', () => {
    render(<PieChartComponent data={mockData} title="Test" showExport={false} />);
    
    expect(screen.queryByRole('button', { name: /Export/i })).not.toBeInTheDocument();
  });

  it('should use custom nameKey and valueKey', () => {
    const customData = [
      { label: 'Category A', amount: 100 },
      { label: 'Category B', amount: 200 },
    ];
    
    const { container } = render(<PieChartComponent data={customData} nameKey="label" valueKey="amount" />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should use custom height', () => {
    const { container } = render(<PieChartComponent data={mockData} height={400} />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should handle empty data gracefully', () => {
    render(<PieChartComponent data={[]} title="Empty Chart" />);
    
    expect(screen.getByText('Empty Chart')).toBeInTheDocument();
  });

  it('should handle multiple data items', () => {
    const largeData = Array.from({ length: 10 }, (_, i) => ({
      name: `Item ${i + 1}`,
      value: Math.random() * 100,
    }));
    
    const { container } = render(<PieChartComponent data={largeData} />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });
});

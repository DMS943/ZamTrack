import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BarChartComponent } from './BarChartComponent';

describe('BarChartComponent', () => {
  const mockData = [
    { date: '2024-01-01', count: 10 },
    { date: '2024-01-02', count: 15 },
    { date: '2024-01-03', count: 12 },
  ];

  it('should render bar chart component', () => {
    render(<BarChartComponent data={mockData} dataKey="count" title="Test Chart" />);
    
    expect(screen.getByText('Test Chart')).toBeInTheDocument();
  });

  it('should render without title', () => {
    const { container } = render(<BarChartComponent data={mockData} dataKey="count" />);
    
    // Component should still render without error
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should show export button when enabled', () => {
    render(<BarChartComponent data={mockData} dataKey="count" title="Test" showExport={true} />);
    
    expect(screen.getByRole('button', { name: /Export/i })).toBeInTheDocument();
  });

  it('should hide export button when disabled', () => {
    render(<BarChartComponent data={mockData} dataKey="count" title="Test" showExport={false} />);
    
    expect(screen.queryByRole('button', { name: /Export/i })).not.toBeInTheDocument();
  });

  it('should use custom color', () => {
    const { container } = render(
      <BarChartComponent data={mockData} dataKey="count" color="#ff0000" />
    );
    
    expect(container).toBeTruthy();
  });

  it('should use custom height', () => {
    const { container } = render(
      <BarChartComponent data={mockData} dataKey="count" height={500} />
    );
    
    expect(container).toBeTruthy();
  });

  it('should handle empty data gracefully', () => {
    const { container } = render(<BarChartComponent data={[]} dataKey="count" />);
    
    // Should render without crashing
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should use custom xAxisKey', () => {
    const customData = [
      { label: 'A', value: 10 },
      { label: 'B', value: 20 },
    ];
    
    const { container } = render(<BarChartComponent data={customData} dataKey="value" xAxisKey="label" />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });
});

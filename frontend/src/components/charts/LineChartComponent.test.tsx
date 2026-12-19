import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { LineChartComponent } from './LineChartComponent';

describe('LineChartComponent', () => {
  const mockData = [
    { date: '2024-01-01', delivered: 50, in_transit: 30, pending: 20 },
    { date: '2024-01-02', delivered: 60, in_transit: 25, pending: 15 },
    { date: '2024-01-03', delivered: 70, in_transit: 20, pending: 10 },
  ];

  it('should render line chart component', () => {
    render(<LineChartComponent data={mockData} dataKeys="delivered" title="Trend" />);
    
    expect(screen.getByText('Trend')).toBeInTheDocument();
  });

  it('should render multiple data keys', () => {
    const { container } = render(
      <LineChartComponent
        data={mockData}
        dataKeys={['delivered', 'in_transit', 'pending']}
        title="Multi-line Chart"
      />
    );
    
    expect(screen.getByText('Multi-line Chart')).toBeInTheDocument();
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should render without title', () => {
    const { container } = render(<LineChartComponent data={mockData} dataKeys="delivered" />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should show export button when enabled', () => {
    render(<LineChartComponent data={mockData} dataKeys="delivered" title="Test" showExport={true} />);
    
    expect(screen.getByRole('button', { name: /Export/i })).toBeInTheDocument();
  });

  it('should hide export button when disabled', () => {
    render(<LineChartComponent data={mockData} dataKeys="delivered" title="Test" showExport={false} />);
    
    expect(screen.queryByRole('button', { name: /Export/i })).not.toBeInTheDocument();
  });

  it('should use custom colors', () => {
    const customColors = ['#ff0000', '#00ff00', '#0000ff'];
    
    const { container } = render(
      <LineChartComponent
        data={mockData}
        dataKeys={['delivered', 'in_transit', 'pending']}
        colors={customColors}
      />
    );
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should use custom xAxisKey', () => {
    const customData = [
      { timestamp: '2024-01-01', value: 100 },
      { timestamp: '2024-01-02', value: 150 },
    ];
    
    const { container } = render(<LineChartComponent data={customData} dataKeys="value" xAxisKey="timestamp" />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should use custom height', () => {
    const { container } = render(<LineChartComponent data={mockData} dataKeys="delivered" height={500} />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });

  it('should handle empty data', () => {
    render(<LineChartComponent data={[]} dataKeys="delivered" title="Empty Chart" />);
    
    expect(screen.getByText('Empty Chart')).toBeInTheDocument();
  });

  it('should handle single data key as string', () => {
    const { container } = render(<LineChartComponent data={mockData} dataKeys="delivered" />);
    
    const svg = container.querySelector('svg');
    expect(svg).toBeTruthy();
  });
});

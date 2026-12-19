import React, { useRef } from 'react';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { exportChartAsPNG } from '@utils/export';

interface PieChartComponentProps {
  data: Array<Record<string, any>>;
  nameKey?: string;
  valueKey?: string;
  title?: string;
  showExport?: boolean;
  height?: number;
}

const COLORS = ['#10b981', '#f59e0b', '#ef4444', '#3b82f6', '#8b5cf6', '#06b6d4'];

export const PieChartComponent: React.FC<PieChartComponentProps> = ({
  data,
  nameKey = 'name',
  valueKey = 'value',
  title,
  showExport = true,
  height = 300,
}) => {
  const chartRef = useRef<HTMLDivElement>(null);

  const handleExport = () => {
    if (chartRef.current) {
      const svg = chartRef.current.querySelector('svg');
      if (svg) {
        const image = new Image();
        const svgString = new XMLSerializer().serializeToString(svg);
        const canvas = document.createElement('canvas');
        canvas.width = svg.clientWidth;
        canvas.height = svg.clientHeight;
        
        image.onload = () => {
          const ctx = canvas.getContext('2d');
          ctx?.drawImage(image, 0, 0);
          exportChartAsPNG(canvas, title || 'chart');
        };
        
        image.src = 'data:image/svg+xml;base64,' + btoa(svgString);
      }
    }
  };

  return (
    <div className="w-full bg-white rounded-lg shadow p-4">
      {title && (
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
          {showExport && (
            <button
              onClick={handleExport}
              className="px-3 py-1 text-sm bg-blue-50 text-blue-600 hover:bg-blue-100 rounded transition-colors"
            >
              Export
            </button>
          )}
        </div>
      )}
      <div ref={chartRef} className="w-full flex justify-center">
        <ResponsiveContainer width="100%" height={height}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, value }) => `${name}: ${value}`}
              outerRadius={80}
              fill="#8884d8"
              dataKey={valueKey}
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: '#fff',
                border: '1px solid #ccc',
                borderRadius: '4px',
              }}
            />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default PieChartComponent;

import React, { useRef } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { exportChartAsPNG } from '@utils/export';

interface LineChartComponentProps {
  data: Array<Record<string, any>>;
  dataKeys: string | string[];
  xAxisKey?: string;
  title?: string;
  colors?: string[];
  showExport?: boolean;
  height?: number;
}

const DEFAULT_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

export const LineChartComponent: React.FC<LineChartComponentProps> = ({
  data,
  dataKeys,
  xAxisKey = 'date',
  title,
  colors = DEFAULT_COLORS,
  showExport = true,
  height = 300,
}) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const keys = Array.isArray(dataKeys) ? dataKeys : [dataKeys];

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
      <div ref={chartRef} className="w-full">
        <ResponsiveContainer width="100%" height={height}>
          <LineChart data={data} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={xAxisKey} />
            <YAxis />
            <Tooltip
              contentStyle={{
                backgroundColor: '#fff',
                border: '1px solid #ccc',
                borderRadius: '4px',
              }}
            />
            <Legend />
            {keys.map((key, index) => (
              <Line
                key={key}
                type="monotone"
                dataKey={key}
                stroke={colors[index % colors.length]}
                dot={false}
                isAnimationActive={false}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default LineChartComponent;

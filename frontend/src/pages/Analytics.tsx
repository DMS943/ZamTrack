import React, { useState, useEffect } from 'react';
import { formatISO } from 'date-fns';
import { analyticsApi } from '@api/apiClient';
import { FilterPanel } from '@components/FilterPanel';
import { BarChartComponent } from '@components/charts/BarChartComponent';
import { PieChartComponent } from '@components/charts/PieChartComponent';
import { LineChartComponent } from '@components/charts/LineChartComponent';
import { LoadingSpinner } from '@components/LoadingSpinner';
import { Alert } from '@components/Alert';
import { useFilterStore } from '@store/filterStore';

export const Analytics: React.FC = () => {
  const { selectedDateRange, selectedStatus, selectedCity } = useFilterStore();
  
  const [metrics, setMetrics] = useState<Record<string, any>>({});
  const [chartData, setChartData] = useState<Record<string, any>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      setError(null);

      const params: Record<string, any> = {
        start_date: formatISO(selectedDateRange.start, { representation: 'date' }),
        end_date: formatISO(selectedDateRange.end, { representation: 'date' }),
      };

      if (selectedStatus.length > 0) {
        params.status = selectedStatus.join(',');
      }
      if (selectedCity.length > 0) {
        params.city = selectedCity.join(',');
      }

      const [shipmentsData] = await Promise.all([
        analyticsApi.getShipmentsAnalytics(params),
        analyticsApi.getDeliveriesAnalytics(params),
      ]);

      // Process metrics
      const totalShipments = shipmentsData.total_shipments || 0;
      const deliveredCount = shipmentsData.delivered_count || 0;
      const averageDeliveryTime = shipmentsData.average_delivery_time || 0;
      const totalRevenue = shipmentsData.total_revenue || 0;
      const deliveredPercent = totalShipments > 0 ? ((deliveredCount / totalShipments) * 100).toFixed(1) : 0;

      setMetrics({
        totalShipments,
        deliveredPercent,
        averageDeliveryTime,
        totalRevenue,
      });

      // Process chart data
      setChartData({
        shipmentVolume: shipmentsData.shipment_volume || [],
        deliveryStatus: shipmentsData.delivery_status || [],
        deliveryTimeline: shipmentsData.delivery_timeline || [],
      });
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load analytics';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, [selectedDateRange, selectedStatus, selectedCity]);

  if (loading) {
    return <LoadingSpinner message="Loading analytics..." />;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-lg shadow-md p-6 text-white">
        <h1 className="text-3xl font-bold mb-2">Analytics Dashboard</h1>
        <p className="text-blue-100">Track shipments, deliveries, and business insights.</p>
      </div>

      {/* Error State */}
      {error && (
        <Alert variant="error" title="Failed to Load Analytics" message={error} dismissible />
      )}

      {/* Filters */}
      <FilterPanel onApply={() => fetchAnalytics()} />

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Total Shipments</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{metrics.totalShipments || 0}</p>
          <p className="text-gray-600 text-sm mt-2">In selected period</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Delivered %</p>
          <p className="text-3xl font-bold text-green-600 mt-2">{metrics.deliveredPercent}%</p>
          <p className="text-gray-600 text-sm mt-2">Success rate</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Avg Delivery Time</p>
          <p className="text-3xl font-bold text-blue-600 mt-2">
            {typeof metrics.averageDeliveryTime === 'number'
              ? metrics.averageDeliveryTime.toFixed(1)
              : 0}
            <span className="text-lg font-normal">h</span>
          </p>
          <p className="text-gray-600 text-sm mt-2">Hours</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Revenue</p>
          <p className="text-3xl font-bold text-purple-600 mt-2">
            ZK{typeof metrics.totalRevenue === 'number' ? metrics.totalRevenue.toFixed(2) : 0}
          </p>
          <p className="text-gray-600 text-sm mt-2">Total revenue</p>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {chartData.shipmentVolume && chartData.shipmentVolume.length > 0 && (
          <BarChartComponent
            data={chartData.shipmentVolume}
            dataKey="count"
            xAxisKey="date"
            title="Shipment Volume (by Day)"
            color="#3b82f6"
          />
        )}
        
        {chartData.deliveryStatus && chartData.deliveryStatus.length > 0 && (
          <PieChartComponent
            data={chartData.deliveryStatus}
            nameKey="status"
            valueKey="count"
            title="Delivery Status Breakdown"
          />
        )}
      </div>

      {/* Timeline Chart */}
      {chartData.deliveryTimeline && chartData.deliveryTimeline.length > 0 && (
        <LineChartComponent
          data={chartData.deliveryTimeline}
          dataKeys={['delivered', 'in_transit', 'pending']}
          xAxisKey="date"
          title="Delivery Timeline Trends"
          height={400}
        />
      )}

      {/* Empty State */}
      {Object.keys(chartData).every((key) => !chartData[key] || chartData[key].length === 0) && (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-600 text-lg">No analytics data available for the selected filters.</p>
          <button
            onClick={() => {
              setError(null);
              fetchAnalytics();
            }}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            Retry
          </button>
        </div>
      )}
    </div>
  );
};

export default Analytics;

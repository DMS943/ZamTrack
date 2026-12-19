import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '@store/authStore';
import { shipmentsApi } from '@api/apiClient';
import { LoadingSpinner } from '@components/LoadingSpinner';
import { Alert } from '@components/Alert';
import { formatDate, getStatusColor, formatStatus } from '@utils/formatters';

interface ShipmentData {
  id: string;
  tracking_number: string;
  status: string;
  origin_city: string;
  destination_city: string;
  created_at: string;
}

interface ApiResponse {
  shipments?: ShipmentData[];
  results?: ShipmentData[];
  count?: number;
}

export const Dashboard: React.FC = () => {
  const user = useAuthStore((state) => state.user);
  const [shipments, setShipments] = useState<ShipmentData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchShipments = async () => {
      try {
        setLoading(true);
        setError(null);
        const response = await shipmentsApi.list({ limit: 5 });
        
        // Handle both possible response formats
        const data = response.shipments || response.results || [];
        setShipments(data);
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Failed to load shipments';
        setError(errorMessage);
        setShipments([]);
      } finally {
        setLoading(false);
      }
    };

    fetchShipments();
  }, []);

  // Calculate stats from shipments
  const totalShipments = shipments.length;
  const inTransit = shipments.filter((s) => s.status === 'in_transit').length;
  const delivered = shipments.filter((s) => s.status === 'delivered').length;
  const pending = shipments.filter((s) => s.status === 'pending').length;

  if (loading) {
    return <LoadingSpinner message="Loading dashboard..." />;
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-lg shadow-md p-6 text-white">
        <h1 className="text-3xl font-bold mb-2">Welcome back, {user?.name}!</h1>
        <p className="text-blue-100">Here's what's happening with your shipments today.</p>
      </div>

      {/* Error State */}
      {error && (
        <Alert variant="error" title="Failed to Load Shipments" message={error} dismissible />
      )}

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Total Shipments</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{totalShipments}</p>
          <p className="text-gray-600 text-sm mt-2">From recent activity</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">In Transit</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{inTransit}</p>
          <p className="text-blue-600 text-sm mt-2">On the way</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Delivered</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{delivered}</p>
          <p className="text-green-600 text-sm mt-2">Successfully completed</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Pending</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{pending}</p>
          <p className="text-orange-600 text-sm mt-2">Awaiting pickup</p>
        </div>
      </div>

      {/* Quick Links */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Shipments</h2>
          <div className="space-y-3">
            {shipments.length === 0 ? (
              <p className="text-gray-600 text-sm">No shipments yet.</p>
            ) : (
              shipments.map((shipment) => {
                const statusColor = getStatusColor(shipment.status);
                return (
                  <div key={shipment.id} className="flex items-center justify-between p-3 bg-gray-50 rounded">
                    <div>
                      <p className="font-medium text-gray-900">{shipment.tracking_number}</p>
                      <p className="text-sm text-gray-600">
                        {shipment.origin_city} → {shipment.destination_city}
                      </p>
                      <p className="text-xs text-gray-500 mt-1">{formatDate(shipment.created_at)}</p>
                    </div>
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${statusColor.badge}`}>
                      {formatStatus(shipment.status)}
                    </span>
                  </div>
                );
              })
            )}
            <Link
              to="/shipments"
              className="inline-block text-blue-600 hover:text-blue-700 text-sm font-medium mt-2"
            >
              View all shipments →
            </Link>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="space-y-3">
            <Link
              to="/shipments/new"
              className="block w-full px-4 py-2 bg-blue-50 text-blue-600 hover:bg-blue-100 rounded-lg font-medium transition-colors text-center"
            >
              Create New Shipment
            </Link>
            <Link
              to="/deliveries"
              className="block w-full px-4 py-2 bg-green-50 text-green-600 hover:bg-green-100 rounded-lg font-medium transition-colors text-center"
            >
              Track Deliveries
            </Link>
            <Link
              to="/account"
              className="block w-full px-4 py-2 bg-gray-50 text-gray-600 hover:bg-gray-100 rounded-lg font-medium transition-colors text-center"
            >
              Account Settings
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

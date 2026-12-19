import React, { useState } from 'react';
import { Link } from 'react-router-dom';

interface ShipmentItem {
  id: string;
  trackingNumber: string;
  destination: string;
  status: 'pending' | 'in_transit' | 'delivered' | 'failed';
  createdAt: string;
}

export const Shipments: React.FC = () => {
  const [shipments] = useState<ShipmentItem[]>([
    {
      id: '1',
      trackingNumber: 'SHP-001234',
      destination: 'New York, NY',
      status: 'delivered',
      createdAt: '2024-01-15',
    },
    {
      id: '2',
      trackingNumber: 'SHP-001233',
      destination: 'Los Angeles, CA',
      status: 'in_transit',
      createdAt: '2024-01-14',
    },
    {
      id: '3',
      trackingNumber: 'SHP-001232',
      destination: 'Chicago, IL',
      status: 'pending',
      createdAt: '2024-01-13',
    },
  ]);

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case 'delivered':
        return 'bg-green-100 text-green-800';
      case 'in_transit':
        return 'bg-blue-100 text-blue-800';
      case 'pending':
        return 'bg-orange-100 text-orange-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const formatStatus = (status: string) => {
    return status.replace('_', ' ').toUpperCase();
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Shipments</h1>
          <p className="text-gray-600 mt-1">Manage and track all your shipments</p>
        </div>
        <Link
          to="/shipments/new"
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors"
        >
          Create Shipment
        </Link>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <input
            type="text"
            placeholder="Search by tracking number..."
            className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <select className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="in_transit">In Transit</option>
            <option value="delivered">Delivered</option>
            <option value="failed">Failed</option>
          </select>
          <input
            type="date"
            className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 font-medium transition-colors">
            Filter
          </button>
        </div>
      </div>

      {/* Shipments Table */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Tracking Number
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Destination
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Status
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Created
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Action
              </th>
            </tr>
          </thead>
          <tbody>
            {shipments.map((shipment) => (
              <tr
                key={shipment.id}
                className="border-b border-gray-200 hover:bg-gray-50 transition-colors"
              >
                <td className="px-6 py-4 text-sm font-medium text-gray-900">
                  {shipment.trackingNumber}
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {shipment.destination}
                </td>
                <td className="px-6 py-4">
                  <span
                    className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusBadgeClass(
                      shipment.status
                    )}`}
                  >
                    {formatStatus(shipment.status)}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {shipment.createdAt}
                </td>
                <td className="px-6 py-4 text-sm">
                  <Link
                    to={`/shipments/${shipment.id}`}
                    className="text-blue-600 hover:text-blue-700 font-medium"
                  >
                    View
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Shipments;

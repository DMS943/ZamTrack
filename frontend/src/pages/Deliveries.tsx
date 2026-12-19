import React, { useState } from 'react';

interface DeliveryItem {
  id: string;
  trackingNumber: string;
  recipient: string;
  address: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  scheduledDate: string;
}

export const Deliveries: React.FC = () => {
  const [deliveries] = useState<DeliveryItem[]>([
    {
      id: '1',
      trackingNumber: 'DLV-001234',
      recipient: 'John Doe',
      address: '123 Main St, New York, NY',
      status: 'completed',
      scheduledDate: '2024-01-15',
    },
    {
      id: '2',
      trackingNumber: 'DLV-001233',
      recipient: 'Jane Smith',
      address: '456 Oak Ave, Los Angeles, CA',
      status: 'in_progress',
      scheduledDate: '2024-01-16',
    },
    {
      id: '3',
      trackingNumber: 'DLV-001232',
      recipient: 'Bob Johnson',
      address: '789 Pine Rd, Chicago, IL',
      status: 'pending',
      scheduledDate: '2024-01-17',
    },
  ]);

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'in_progress':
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
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Deliveries</h1>
        <p className="text-gray-600 mt-1">Track all deliveries and their status</p>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <input
            type="text"
            placeholder="Search by recipient or tracking..."
            className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <select className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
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

      {/* Deliveries Table */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Tracking Number
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Recipient
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Address
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Status
              </th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
                Scheduled
              </th>
            </tr>
          </thead>
          <tbody>
            {deliveries.map((delivery) => (
              <tr
                key={delivery.id}
                className="border-b border-gray-200 hover:bg-gray-50 transition-colors"
              >
                <td className="px-6 py-4 text-sm font-medium text-gray-900">
                  {delivery.trackingNumber}
                </td>
                <td className="px-6 py-4 text-sm text-gray-900">{delivery.recipient}</td>
                <td className="px-6 py-4 text-sm text-gray-600">{delivery.address}</td>
                <td className="px-6 py-4">
                  <span
                    className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusBadgeClass(
                      delivery.status
                    )}`}
                  >
                    {formatStatus(delivery.status)}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {delivery.scheduledDate}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Deliveries;

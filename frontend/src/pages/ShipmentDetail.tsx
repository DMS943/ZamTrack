import React from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';

export const ShipmentDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  // Mock data - in real app, fetch from API
  const shipment = {
    id,
    trackingNumber: 'SHP-001234',
    destination: 'New York, NY',
    origin: 'Los Angeles, CA',
    status: 'in_transit',
    createdAt: '2024-01-15',
    estimatedDelivery: '2024-01-18',
    currentLocation: 'Memphis, TN',
    weight: '5.2 lbs',
    tracking: [
      { timestamp: '2024-01-15T10:00:00', location: 'Los Angeles, CA', status: 'Picked up' },
      { timestamp: '2024-01-16T14:30:00', location: 'Phoenix, AZ', status: 'In transit' },
      { timestamp: '2024-01-17T08:15:00', location: 'Memphis, TN', status: 'Processing' },
    ],
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <button
            onClick={() => navigate('/shipments')}
            className="text-blue-600 hover:text-blue-700 text-sm font-medium mb-2"
          >
            ← Back to Shipments
          </button>
          <h1 className="text-3xl font-bold text-gray-900">{shipment.trackingNumber}</h1>
        </div>
        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
          In Transit
        </span>
      </div>

      {/* Main Info */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Shipment Details */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Shipment Details</h2>
          <div className="space-y-4">
            <div>
              <p className="text-sm text-gray-600">Origin</p>
              <p className="font-medium text-gray-900">{shipment.origin}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Destination</p>
              <p className="font-medium text-gray-900">{shipment.destination}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Current Location</p>
              <p className="font-medium text-gray-900">{shipment.currentLocation}</p>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Weight</p>
                <p className="font-medium text-gray-900">{shipment.weight}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Est. Delivery</p>
                <p className="font-medium text-gray-900">{shipment.estimatedDelivery}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Timeline */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Tracking Timeline</h2>
          <div className="space-y-4">
            {shipment.tracking.map((event, index) => (
              <div key={index} className="flex gap-4">
                <div className="flex flex-col items-center">
                  <div className="w-3 h-3 bg-blue-600 rounded-full"></div>
                  {index < shipment.tracking.length - 1 && (
                    <div className="w-0.5 h-12 bg-gray-300 my-1"></div>
                  )}
                </div>
                <div>
                  <p className="font-medium text-gray-900">{event.status}</p>
                  <p className="text-sm text-gray-600">{event.location}</p>
                  <p className="text-xs text-gray-500">
                    {new Date(event.timestamp).toLocaleString()}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Actions</h2>
        <div className="flex gap-4">
          <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors">
            Print Label
          </button>
          <button className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 font-medium transition-colors">
            Contact Support
          </button>
          <button className="px-4 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 font-medium transition-colors">
            Cancel Shipment
          </button>
        </div>
      </div>
    </div>
  );
};

export default ShipmentDetail;

import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { shipmentsApi } from '@api/apiClient';
import { Alert } from '@components/Alert';

interface TrackingEvent {
  timestamp: string;
  location: string;
  status: string;
}

interface ShipmentDetailData {
  id: string;
  trackingNumber: string;
  destination: string;
  origin: string;
  status: 'pending' | 'in_transit' | 'delivered' | 'failed';
  createdAt: string;
  estimatedDelivery?: string;
  currentLocation?: string;
  weight?: string;
  tracking?: TrackingEvent[];
}

export const ShipmentDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [shipment, setShipment] = useState<ShipmentDetailData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadShipment();
  }, [id]);

  const loadShipment = async () => {
    if (!id) return;
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await shipmentsApi.detail(id);
      setShipment(response);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to load shipment';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadgeColor = (status: string) => {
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

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-gray-600">Loading shipment details...</p>
        </div>
      </div>
    );
  }

  if (error || !shipment) {
    return (
      <div className="space-y-6">
        <div className="bg-white rounded-lg shadow p-6">
          <Alert
            type="error"
            title="Error"
            message={error || 'Shipment not found'}
          />
          <button
            onClick={() => navigate('/shipments')}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium"
          >
            Back to Shipments
          </button>
        </div>
      </div>
    );
  }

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
        <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getStatusBadgeColor(shipment.status)}`}>
          {formatStatus(shipment.status)}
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
            {shipment.currentLocation && (
              <div>
                <p className="text-sm text-gray-600">Current Location</p>
                <p className="font-medium text-gray-900">{shipment.currentLocation}</p>
              </div>
            )}
            <div className="grid grid-cols-2 gap-4">
              {shipment.weight && (
                <div>
                  <p className="text-sm text-gray-600">Weight</p>
                  <p className="font-medium text-gray-900">{shipment.weight}</p>
                </div>
              )}
              {shipment.estimatedDelivery && (
                <div>
                  <p className="text-sm text-gray-600">Est. Delivery</p>
                  <p className="font-medium text-gray-900">{shipment.estimatedDelivery}</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Timeline */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Tracking Timeline</h2>
          {shipment.tracking && shipment.tracking.length > 0 ? (
            <div className="space-y-4">
              {shipment.tracking.map((event, index) => (
                <div key={index} className="flex gap-4">
                  <div className="flex flex-col items-center">
                    <div className="w-3 h-3 bg-blue-600 rounded-full"></div>
                    {index < shipment.tracking!.length - 1 && (
                      <div className="w-0.5 h-12 bg-gray-300 my-1"></div>
                    )}
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{event.status}</p>
                    <p className="text-sm text-gray-600">{event.location}</p>
                    <p className="text-xs text-gray-500">{formatDate(event.timestamp)}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-600 text-sm">No tracking events yet</p>
          )}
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
          {shipment.status !== 'delivered' && (
            <button className="px-4 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 font-medium transition-colors">
              Cancel Shipment
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default ShipmentDetail;

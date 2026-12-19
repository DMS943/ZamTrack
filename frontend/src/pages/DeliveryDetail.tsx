import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { deliveriesApi } from '@api/apiClient';
import { useAuthStore } from '@store/authStore';
import { Alert } from '@components/Alert';

interface DeliveryData {
  id: string;
  trackingNumber: string;
  recipient: string;
  recipientPhone: string;
  address: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  scheduledDate: string;
  assignedCourier?: string;
  notes?: string;
  proofOfDelivery?: {
    signature?: string;
    photo?: string;
    timestamp?: string;
  };
}

export const DeliveryDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const userRole = useAuthStore((state) => state.user?.role);
  
  const [delivery, setDelivery] = useState<DeliveryData | null>(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notes, setNotes] = useState('');
  const [showRescheduleForm, setShowRescheduleForm] = useState(false);
  const [newDate, setNewDate] = useState('');
  const [alertMessage, setAlertMessage] = useState<{ type: 'success' | 'error'; message: string } | null>(null);

  useEffect(() => {
    loadDelivery();
  }, [id]);

  const loadDelivery = async () => {
    if (!id) return;
    
    try {
      setLoading(true);
      setError(null);
      const data = await deliveriesApi.detail(id);
      setDelivery(data);
      setNotes(data.notes || '');
      setNewDate(data.scheduledDate);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to load delivery';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkComplete = async () => {
    if (!id) return;
    
    setUpdating(true);
    setAlertMessage(null);

    try {
      await deliveriesApi.update(id, {
        status: 'completed',
        notes,
      });
      
      setAlertMessage({
        type: 'success',
        message: 'Delivery marked as completed!',
      });
      
      setTimeout(() => {
        navigate('/deliveries');
      }, 1500);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to update delivery';
      setAlertMessage({
        type: 'error',
        message: errorMessage,
      });
    } finally {
      setUpdating(false);
    }
  };

  const handleMarkFailed = async () => {
    if (!id) return;
    
    if (!notes.trim()) {
      setAlertMessage({
        type: 'error',
        message: 'Please provide a reason for failure',
      });
      return;
    }

    setUpdating(true);
    setAlertMessage(null);

    try {
      await deliveriesApi.update(id, {
        status: 'failed',
        notes,
      });
      
      setAlertMessage({
        type: 'success',
        message: 'Delivery marked as failed',
      });
      
      setTimeout(() => {
        navigate('/deliveries');
      }, 1500);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to update delivery';
      setAlertMessage({
        type: 'error',
        message: errorMessage,
      });
    } finally {
      setUpdating(false);
    }
  };

  const handleReschedule = async () => {
    if (!id || !newDate) return;

    setUpdating(true);
    setAlertMessage(null);

    try {
      await deliveriesApi.update(id, {
        scheduledDate: newDate,
      });
      
      setAlertMessage({
        type: 'success',
        message: 'Delivery rescheduled successfully!',
      });
      
      setShowRescheduleForm(false);
      await loadDelivery();
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to reschedule delivery';
      setAlertMessage({
        type: 'error',
        message: errorMessage,
      });
    } finally {
      setUpdating(false);
    }
  };

  const getStatusBadgeColor = (status: string) => {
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

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-gray-600">Loading delivery details...</p>
        </div>
      </div>
    );
  }

  if (error || !delivery) {
    return (
      <div className="space-y-6">
        <div className="bg-white rounded-lg shadow p-6">
          <Alert
            type="error"
            title="Error"
            message={error || 'Delivery not found'}
          />
          <button
            onClick={() => navigate('/deliveries')}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium"
          >
            Back to Deliveries
          </button>
        </div>
      </div>
    );
  }

  const isStaff = userRole === 'admin' || userRole === 'operator';
  const isDriver = userRole === 'driver';
  const canUpdate = (isStaff || isDriver) && delivery.status !== 'completed' && delivery.status !== 'failed';

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <button
            onClick={() => navigate('/deliveries')}
            className="text-blue-600 hover:text-blue-700 text-sm font-medium mb-2"
          >
            ← Back to Deliveries
          </button>
          <h1 className="text-3xl font-bold text-gray-900">{delivery.trackingNumber}</h1>
        </div>
        <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getStatusBadgeColor(delivery.status)}`}>
          {formatStatus(delivery.status)}
        </span>
      </div>

      {/* Alert Messages */}
      {alertMessage && (
        <Alert
          type={alertMessage.type}
          title={alertMessage.type === 'success' ? 'Success' : 'Error'}
          message={alertMessage.message}
        />
      )}

      {/* Main Content */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Delivery Information */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Delivery Information</h2>
          <div className="space-y-4">
            <div>
              <p className="text-sm text-gray-600">Recipient</p>
              <p className="font-medium text-gray-900">{delivery.recipient}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Phone</p>
              <p className="font-medium text-gray-900">{delivery.recipientPhone}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Address</p>
              <p className="font-medium text-gray-900">{delivery.address}</p>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Scheduled Date</p>
                <p className="font-medium text-gray-900">{delivery.scheduledDate}</p>
              </div>
              {delivery.assignedCourier && (
                <div>
                  <p className="text-sm text-gray-600">Assigned Courier</p>
                  <p className="font-medium text-gray-900">{delivery.assignedCourier}</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Proof of Delivery */}
        {delivery.proofOfDelivery && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Proof of Delivery</h2>
            <div className="space-y-4">
              {delivery.proofOfDelivery.timestamp && (
                <div>
                  <p className="text-sm text-gray-600">Completed At</p>
                  <p className="font-medium text-gray-900">{delivery.proofOfDelivery.timestamp}</p>
                </div>
              )}
              {delivery.proofOfDelivery.signature && (
                <div>
                  <p className="text-sm text-gray-600">Signature</p>
                  <div className="mt-2 p-4 bg-gray-100 rounded border border-gray-200">
                    <p className="text-sm text-gray-600">Signature received</p>
                  </div>
                </div>
              )}
              {delivery.proofOfDelivery.photo && (
                <div>
                  <p className="text-sm text-gray-600">Photo</p>
                  <div className="mt-2 p-4 bg-gray-100 rounded border border-gray-200">
                    <p className="text-sm text-gray-600">Photo received</p>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Notes Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Delivery Notes</h2>
        <textarea
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Add or update delivery notes..."
          rows={4}
          disabled={!canUpdate}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
        />
      </div>

      {/* Reschedule Section */}
      {canUpdate && delivery.status === 'pending' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Reschedule Delivery</h2>
            {!showRescheduleForm && (
              <button
                onClick={() => setShowRescheduleForm(true)}
                className="px-4 py-2 bg-blue-100 text-blue-600 rounded-lg hover:bg-blue-200 font-medium transition-colors"
              >
                Reschedule
              </button>
            )}
          </div>
          
          {showRescheduleForm && (
            <div className="space-y-4">
              <div>
                <label htmlFor="newDate" className="block text-sm font-medium text-gray-700 mb-1">
                  New Date
                </label>
                <input
                  id="newDate"
                  type="date"
                  value={newDate}
                  onChange={(e) => setNewDate(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div className="flex gap-4">
                <button
                  onClick={handleReschedule}
                  disabled={updating || !newDate}
                  className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {updating ? 'Updating...' : 'Confirm Reschedule'}
                </button>
                <button
                  onClick={() => setShowRescheduleForm(false)}
                  className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 font-medium transition-colors"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Actions */}
      {canUpdate && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Actions</h2>
          <div className="flex flex-wrap gap-4">
            {delivery.status === 'pending' && (
              <button
                onClick={() => {
                  // Update status to in_progress
                  if (id) {
                    deliveriesApi.update(id, { status: 'in_progress' }).then(() => {
                      loadDelivery();
                    });
                  }
                }}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors"
              >
                Start Delivery
              </button>
            )}
            
            {delivery.status !== 'completed' && delivery.status !== 'failed' && (
              <>
                <button
                  onClick={handleMarkComplete}
                  disabled={updating}
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {updating ? 'Updating...' : 'Mark as Completed'}
                </button>
                <button
                  onClick={handleMarkFailed}
                  disabled={updating}
                  className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {updating ? 'Updating...' : 'Mark as Failed'}
                </button>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default DeliveryDetail;

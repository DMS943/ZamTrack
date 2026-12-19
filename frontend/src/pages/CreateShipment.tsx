import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { shipmentsApi } from '@api/apiClient';
import { useAuthStore } from '@store/authStore';
import { Alert } from '@components/Alert';

interface FormData {
  recipientName: string;
  recipientPhone: string;
  origin: string;
  destination: string;
  description: string;
}

interface FormErrors {
  [key: string]: string;
}

export const CreateShipment: React.FC = () => {
  const navigate = useNavigate();
  const userRole = useAuthStore((state) => state.user?.role);
  
  const [formData, setFormData] = useState<FormData>({
    recipientName: '',
    recipientPhone: '',
    origin: '',
    destination: '',
    description: '',
  });

  const [errors, setErrors] = useState<FormErrors>({});
  const [loading, setLoading] = useState(false);
  const [alertMessage, setAlertMessage] = useState<{ type: 'success' | 'error'; message: string } | null>(null);

  // Zambian cities list
  const zambianCities = [
    'Lusaka',
    'Livingstone',
    'Kitwe',
    'Ndola',
    'Kabwe',
    'Chingola',
    'Mufulira',
    'Kalulushi',
    'Chipata',
    'Mazabuka',
    'Monze',
    'Kasama',
    'Mansa',
    'Solwezi',
    'Kasumbalesa',
  ];

  // Validate Zambian phone number format: +260 or 0, followed by digits
  const validatePhoneNumber = (phone: string): boolean => {
    const cleanPhone = phone.replace(/\s/g, '');
    // Zambian format: +260XXXXXXXXX or 0XXXXXXXXX
    return /^(\+260|0)[0-9]{9}$/.test(cleanPhone);
  };

  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};

    if (!formData.recipientName.trim()) {
      newErrors.recipientName = 'Recipient name is required';
    }

    if (!formData.recipientPhone.trim()) {
      newErrors.recipientPhone = 'Recipient phone is required';
    } else if (!validatePhoneNumber(formData.recipientPhone)) {
      newErrors.recipientPhone = 'Invalid Zambian phone number format (e.g., +260123456789)';
    }

    if (!formData.origin) {
      newErrors.origin = 'Origin city is required';
    }

    if (!formData.destination) {
      newErrors.destination = 'Destination city is required';
    }

    if (formData.origin === formData.destination) {
      newErrors.destination = 'Origin and destination must be different';
    }

    if (!formData.description.trim()) {
      newErrors.description = 'Description is required';
    } else if (formData.description.trim().length < 3) {
      newErrors.description = 'Description must be at least 3 characters';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleInputChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    // Clear error for this field when user starts typing
    if (errors[name]) {
      setErrors((prev) => {
        const newErrors = { ...prev };
        delete newErrors[name];
        return newErrors;
      });
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    setAlertMessage(null);

    try {
      const response = await shipmentsApi.create({
        recipientName: formData.recipientName,
        recipientPhone: formData.recipientPhone,
        origin: formData.origin,
        destination: formData.destination,
        description: formData.description,
      });

      setAlertMessage({
        type: 'success',
        message: 'Shipment created successfully!',
      });

      // Redirect to shipment detail after 1 second
      setTimeout(() => {
        navigate(`/shipments/${response.id}`);
      }, 1000);
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        error.message ||
        'Failed to create shipment';
      setAlertMessage({
        type: 'error',
        message: errorMessage,
      });
    } finally {
      setLoading(false);
    }
  };

  // Only allow staff to create shipments
  if (userRole === 'driver') {
    return (
      <div className="space-y-6 max-w-2xl">
        <div className="bg-white rounded-lg shadow p-6">
          <Alert
            type="error"
            title="Access Denied"
            message="Only staff members can create shipments."
          />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-2xl">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Create Shipment</h1>
        <p className="text-gray-600 mt-1">Create a new shipment for delivery</p>
      </div>

      {/* Alert Messages */}
      {alertMessage && (
        <Alert
          type={alertMessage.type}
          title={alertMessage.type === 'success' ? 'Success' : 'Error'}
          message={alertMessage.message}
        />
      )}

      {/* Form */}
      <div className="bg-white rounded-lg shadow p-6">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Recipient Name */}
          <div>
            <label htmlFor="recipientName" className="block text-sm font-medium text-gray-700 mb-1">
              Recipient Name *
            </label>
            <input
              id="recipientName"
              type="text"
              name="recipientName"
              value={formData.recipientName}
              onChange={handleInputChange}
              placeholder="Enter recipient name"
              className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 ${
                errors.recipientName
                  ? 'border-red-300 focus:ring-red-500'
                  : 'border-gray-300 focus:ring-blue-500'
              }`}
            />
            {errors.recipientName && (
              <p className="text-red-600 text-sm mt-1">{errors.recipientName}</p>
            )}
          </div>

          {/* Recipient Phone */}
          <div>
            <label htmlFor="recipientPhone" className="block text-sm font-medium text-gray-700 mb-1">
              Recipient Phone *
            </label>
            <input
              id="recipientPhone"
              type="tel"
              name="recipientPhone"
              value={formData.recipientPhone}
              onChange={handleInputChange}
              placeholder="e.g., +260123456789 or 0123456789"
              className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 ${
                errors.recipientPhone
                  ? 'border-red-300 focus:ring-red-500'
                  : 'border-gray-300 focus:ring-blue-500'
              }`}
            />
            {errors.recipientPhone && (
              <p className="text-red-600 text-sm mt-1">{errors.recipientPhone}</p>
            )}
          </div>

          {/* Origin City */}
          <div>
            <label htmlFor="origin" className="block text-sm font-medium text-gray-700 mb-1">
              Origin City *
            </label>
            <select
              id="origin"
              name="origin"
              value={formData.origin}
              onChange={handleInputChange}
              className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 ${
                errors.origin
                  ? 'border-red-300 focus:ring-red-500'
                  : 'border-gray-300 focus:ring-blue-500'
              }`}
            >
              <option value="">Select origin city</option>
              {zambianCities.map((city) => (
                <option key={city} value={city}>
                  {city}
                </option>
              ))}
            </select>
            {errors.origin && (
              <p className="text-red-600 text-sm mt-1">{errors.origin}</p>
            )}
          </div>

          {/* Destination City */}
          <div>
            <label htmlFor="destination" className="block text-sm font-medium text-gray-700 mb-1">
              Destination City *
            </label>
            <select
              id="destination"
              name="destination"
              value={formData.destination}
              onChange={handleInputChange}
              className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 ${
                errors.destination
                  ? 'border-red-300 focus:ring-red-500'
                  : 'border-gray-300 focus:ring-blue-500'
              }`}
            >
              <option value="">Select destination city</option>
              {zambianCities.map((city) => (
                <option key={city} value={city}>
                  {city}
                </option>
              ))}
            </select>
            {errors.destination && (
              <p className="text-red-600 text-sm mt-1">{errors.destination}</p>
            )}
          </div>

          {/* Description */}
          <div>
            <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-1">
              Description *
            </label>
            <textarea
              id="description"
              name="description"
              value={formData.description}
              onChange={handleInputChange}
              placeholder="Enter shipment description"
              rows={4}
              className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 ${
                errors.description
                  ? 'border-red-300 focus:ring-red-500'
                  : 'border-gray-300 focus:ring-blue-500'
              }`}
            />
            {errors.description && (
              <p className="text-red-600 text-sm mt-1">{errors.description}</p>
            )}
          </div>

          {/* Form Actions */}
          <div className="flex gap-4 pt-4">
            <button
              type="submit"
              disabled={loading}
              className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  Creating...
                </span>
              ) : (
                'Create Shipment'
              )}
            </button>
            <button
              type="button"
              onClick={() => navigate('/shipments')}
              className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 font-medium transition-colors"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateShipment;

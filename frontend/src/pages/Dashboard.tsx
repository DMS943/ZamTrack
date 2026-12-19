import React from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '@store/authStore';

export const Dashboard: React.FC = () => {
  const user = useAuthStore((state) => state.user);

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-lg shadow-md p-6 text-white">
        <h1 className="text-3xl font-bold mb-2">Welcome back, {user?.name}!</h1>
        <p className="text-blue-100">Here's what's happening with your shipments today.</p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Total Shipments</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">1,234</p>
          <p className="text-green-600 text-sm mt-2">+12% from last month</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">In Transit</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">342</p>
          <p className="text-blue-600 text-sm mt-2">3 hours average delivery</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Delivered</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">892</p>
          <p className="text-green-600 text-sm mt-2">99.8% on-time</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Pending</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">45</p>
          <p className="text-orange-600 text-sm mt-2">Awaiting pickup</p>
        </div>
      </div>

      {/* Quick Links */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Shipments</h2>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <div>
                <p className="font-medium text-gray-900">SHP-001234</p>
                <p className="text-sm text-gray-600">New York, NY</p>
              </div>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                Delivered
              </span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <div>
                <p className="font-medium text-gray-900">SHP-001233</p>
                <p className="text-sm text-gray-600">Los Angeles, CA</p>
              </div>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                In Transit
              </span>
            </div>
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
              to="/shipments"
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

import React, { Suspense, lazy } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { MainLayout } from './layouts/MainLayout'
import { AuthLayout } from './layouts/AuthLayout'
import { ProtectedRoute } from './components/ProtectedRoute'
import { useAuthStore } from './stores/authStore'

// Lazy-load page components
const Dashboard = lazy(() => import('./pages/Dashboard').then(m => ({ default: m.Dashboard })))
const Shipments = lazy(() => import('./pages/Shipments').then(m => ({ default: m.Shipments })))
const ShipmentDetail = lazy(() => import('./pages/ShipmentDetail').then(m => ({ default: m.ShipmentDetail })))
const CreateShipment = lazy(() => import('./pages/CreateShipment').then(m => ({ default: m.CreateShipment })))
const Deliveries = lazy(() => import('./pages/Deliveries').then(m => ({ default: m.Deliveries })))
const DeliveryDetail = lazy(() => import('./pages/DeliveryDetail').then(m => ({ default: m.DeliveryDetail })))
const Account = lazy(() => import('./pages/Account').then(m => ({ default: m.Account })))
const Analytics = lazy(() => import('./pages/Analytics').then(m => ({ default: m.Analytics })))
const Reports = lazy(() => import('./pages/Reports').then(m => ({ default: m.Reports })))

// Auth pages (no lazy loading - they should load quickly)
import { Login } from './pages/auth/Login'
import { Register } from './pages/auth/Register'

// Loading fallback
const LoadingFallback = () => (
  <div className="flex items-center justify-center min-h-screen">
    <div className="text-center">
      <div className="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mx-auto mb-4"></div>
      <p className="text-gray-600">Loading...</p>
    </div>
  </div>
)

function App() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  const token = useAuthStore((state) => state.token)

  return (
    <Router>
      <Suspense fallback={<LoadingFallback />}>
        <Routes>
          {/* Public Routes */}
          <Route
            path="/login"
            element={
              isAuthenticated && token ? (
                <Navigate to="/dashboard" replace />
              ) : (
                <AuthLayout title="Sign In" subtitle="Welcome back to ZamTrack">
                  <Login />
                </AuthLayout>
              )
            }
          />
          <Route
            path="/register"
            element={
              isAuthenticated && token ? (
                <Navigate to="/dashboard" replace />
              ) : (
                <AuthLayout title="Create Account" subtitle="Join ZamTrack today">
                  <Register />
                </AuthLayout>
              )
            }
          />

          {/* Protected Routes */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <Dashboard />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/shipments"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <Shipments />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/shipments/new"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <CreateShipment />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/shipments/:id"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <ShipmentDetail />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/deliveries"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <Deliveries />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/deliveries/:id"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <DeliveryDetail />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/account"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <Account />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/analytics"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <Analytics />
                </MainLayout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/reports"
            element={
              <ProtectedRoute>
                <MainLayout>
                  <Reports />
                </MainLayout>
              </ProtectedRoute>
            }
          />

          {/* Redirect root to dashboard or login */}
          <Route path="/" element={<Navigate to="/dashboard" replace />} />

          {/* 404 Fallback */}
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </Suspense>
    </Router>
  )
}

export default App

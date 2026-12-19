# ZamTrack Frontend Features Documentation

## Overview

This document describes the Phase 7 frontend features for the ZamTrack MVP logistics platform. It includes 7 production-ready React pages with real API integration, comprehensive utilities, custom hooks, state management, and testing coverage.

## Pages

### 1. Dashboard (`src/pages/Dashboard.tsx`)

The main landing page after authentication that provides an at-a-glance overview of the logistics system.

**Features:**
- Welcome greeting with user's name
- Quick stats displaying:
  - Total shipments
  - In-transit shipments
  - Delivered shipments
  - Pending shipments
- Recent shipments list (last 5)
- Quick action links to other pages

**API Integration:**
- Fetches dashboard stats from API (can be extended)

**UI Components:**
- Card layout with Tailwind CSS
- Status badges with color coding
- Navigation links using React Router

---

### 2. Shipments List (`src/pages/Shipments.tsx`)

Display and manage all shipments with search, filtering, and pagination capabilities.

**Features:**
- Table view of all shipments
- Search by tracking number
- Filter by status (pending, in-transit, delivered, failed)
- Date filtering support
- Pagination controls
- Create new shipment button
- Empty state handling
- Loading state indicator

**API Integration:**
- `GET /api/v1/shipments/?search=X&status=Y&ordering=Z&page=N`
- Params: `search`, `status`, `page`, `limit`

**State Management:**
- Uses `useShipmentsStore` for filter persistence
- Maintains pagination state

**Form Validation:**
- Client-side filtering validation

---

### 3. Shipment Detail (`src/pages/ShipmentDetail.tsx`)

Display comprehensive information about a single shipment including its tracking timeline.

**Features:**
- Full shipment information display
- Origin and destination details
- Current location tracking
- Shipment status badge
- Tracking timeline with events
- Action buttons (Print Label, Contact Support, Cancel)
- Error handling and fallback UI

**API Integration:**
- `GET /api/v1/shipments/{id}/`
- `GET /api/v1/shipments/{id}/events/`

**UI Components:**
- Two-column layout
- Timeline component with event markers
- Status badge with dynamic colors

---

### 4. Create Shipment (`src/pages/CreateShipment.tsx`)

Form for creating new shipments with comprehensive validation.

**Features:**
- Recipient information form
- Origin/destination city selection from predefined Zambian cities
- Description input with validation
- Phone number validation for Zambian format (+260 or 09 prefix)
- Real-time error display
- Loading state during submission
- Success/error feedback

**Form Fields:**
- Recipient Name (required, text)
- Recipient Phone (required, Zambian format: +260XXXXXXXXX or 0XXXXXXXXX)
- Origin City (required, select from list)
- Destination City (required, select from list, must differ from origin)
- Description (required, min 3 characters)

**Validation Rules:**
- All fields required
- Phone must match Zambian format
- Origin and destination must be different
- Description minimum 3 characters
- Role-based access (staff/admin only)

**API Integration:**
- `POST /api/v1/shipments/`

**State Management:**
- Local form state with validation
- Error messages cleared on input change

---

### 5. Deliveries List (`src/pages/Deliveries.tsx`)

Display and manage all delivery assignments.

**Features:**
- Table view of all deliveries
- Filter by status (pending, in-progress, completed, failed)
- Date filtering support
- Pagination controls
- Empty state handling
- Loading state indicator
- Recipient and address information

**API Integration:**
- `GET /api/v1/deliveries/?status=X&ordering=Y&page=N`
- Params: `status`, `page`, `limit`

**UI Components:**
- Status badges with dynamic colors
- Table layout with responsive design

---

### 6. Delivery Detail (`src/pages/DeliveryDetail.tsx`)

Detailed view of a delivery assignment with status update capabilities.

**Features:**
- Complete delivery information
- Recipient contact details
- Scheduled delivery date
- Assigned courier information
- Proof of delivery section (signature/photo)
- Delivery notes editor
- Reschedule functionality (for pending deliveries)
- Status update buttons:
  - Start Delivery (pending → in_progress)
  - Mark as Completed
  - Mark as Failed (with reason requirement)
- Role-based action visibility (staff vs driver)

**API Integration:**
- `GET /api/v1/deliveries/{id}/`
- `PATCH /api/v1/deliveries/{id}/` (status updates, reschedule)

**State Management:**
- Local state for form changes
- Loading state during updates

---

### 7. Account Settings (`src/pages/Account.tsx`)

User profile and account management page.

**Features:**
- Profile display (read-only):
  - Full name
  - Email address
  - User role
- Preferences section:
  - Email notification toggle
  - Marketing email preferences
- Security section:
  - Change password form
  - Two-factor authentication toggle
  - Current password validation
  - New password confirmation
- Session management:
  - Logout button
- Danger zone:
  - Delete account option with confirmation

**API Integration:**
- `GET /api/v1/auth/profile/`
- `PATCH /api/v1/auth/profile/`
- `POST /api/v1/auth/change-password`

**Form Validation:**
- Current password required for changes
- New password minimum 6 characters
- Password confirmation match validation

---

## UI Utilities

### Components

**LoadingSpinner** (`src/components/LoadingSpinner.tsx`)
- Animated loading indicator
- Sizes: small, medium, large
- Optional message text
- Full-screen mode support

**EmptyState** (`src/components/EmptyState.tsx`)
- Empty data display
- Customizable icon, title, message
- Action button support

**Alert** (enhanced `src/components/Alert.tsx`)
- Flexible alert component
- Variants: info, success, warning, error
- Supports both `variant` and `type` props
- Message prop for text content
- Dismissible option

**ProtectedRoute** (existing)
- Authentication guard for private routes

### Utility Functions

**formatters.ts** (`src/utils/formatters.ts`)

```typescript
// Date formatting
formatDate(date: string | Date): string
// Output: "Jan 15, 2024"

formatDateTime(date: string | Date): string
// Output: "Jan 15, 2024, 2:30 PM"

// Phone formatting
formatPhone(phone: string): string
// Input: "+260123456789" → Output: "+260 123 456 789"
// Input: "0123456789" → Output: "0123 456 789"

// Currency formatting
formatCurrency(amount: number | string, currency: 'ZMW'): string
// Output: "ZMW 1,000.00"

// Status utilities
getStatusColor(status: string): { bg: string; text: string; badge: string }
// Returns Tailwind color classes for status

formatStatus(status: string): string
// Input: "in_transit" → Output: "In Transit"

// Text utilities
truncateText(text: string, maxLength: number): string
// Truncates to specified length with ellipsis
```

---

## Custom Hooks

### useApi

**Location:** `src/hooks/useApi.ts`

Generic hook for making API calls with built-in loading and error handling.

```typescript
const { data, loading, error, refetch } = useApi<T>(
  endpoint: string | null,
  method: 'GET' | 'POST' | 'PATCH' | 'DELETE' = 'GET',
  data?: Record<string, any>,
  dependencies?: any[]
)
```

**Features:**
- Automatic loading state management
- Error handling and display
- Request body support (POST/PATCH)
- Dependency array for re-fetching
- Manual refetch capability

**Example:**
```typescript
const { data: shipments, loading, error } = useApi<Shipment[]>(
  '/shipments',
  'GET',
  undefined,
  [filters]
)
```

### useDebounce

**Location:** `src/hooks/useDebounce.ts`

Debounce values for search inputs, autocomplete, etc.

```typescript
const debouncedValue = useDebounce<T>(value: T, delay: number = 500): T
```

**Features:**
- Configurable delay (default 500ms)
- Prevents unnecessary API calls
- Cancels previous timeout on rapid changes
- Works with any data type

**Example:**
```typescript
const [searchTerm, setSearchTerm] = useState('')
const debouncedSearch = useDebounce(searchTerm, 300)

useEffect(() => {
  if (debouncedSearch) {
    searchShipments(debouncedSearch)
  }
}, [debouncedSearch])
```

---

## State Management

### Zustand Stores

**shipmentsStore** (`src/stores/shipmentsStore.ts`)

```typescript
interface ShipmentsState {
  shipments: Shipment[]
  filters: ShipmentFilters
  selectedShipment: Shipment | null
  
  setShipments: (shipments: Shipment[]) => void
  setFilters: (filters: ShipmentFilters) => void
  selectShipment: (shipment: Shipment | null) => void
  addShipment: (shipment: Shipment) => void
  updateShipment: (shipment: Shipment) => void
  removeShipment: (id: string) => void
}
```

Persists filters to localStorage for session continuity.

**deliveriesStore** (`src/stores/deliveriesStore.ts`)

```typescript
interface DeliveriesState {
  deliveries: Delivery[]
  assignments: Assignment[]
  
  setDeliveries: (deliveries: Delivery[]) => void
  setAssignments: (assignments: Assignment[]) => void
  addDelivery: (delivery: Delivery) => void
  updateDelivery: (delivery: Delivery) => void
  removeDelivery: (id: string) => void
  addAssignment: (assignment: Assignment) => void
  updateAssignment: (assignment: Assignment) => void
}
```

Persists assignments to localStorage.

---

## API Integration Guide

### Base Setup

All API calls go through `src/api/apiClient.ts` which:
- Sets base URL: `http://localhost:8000/api/v1`
- Injects JWT token from auth store
- Handles 401/403 responses (redirects to login)

### Endpoints Used

```
GET    /shipments
GET    /shipments/{id}
GET    /shipments/{id}/events
POST   /shipments
GET    /deliveries
GET    /deliveries/{id}
PATCH  /deliveries/{id}
GET    /auth/profile
PATCH  /auth/profile
POST   /auth/change-password
```

### Error Handling

All pages implement:
- Try/catch with Zustand error state
- User-friendly error messages
- Loading states during requests
- Automatic token refresh on 401

---

## Form Validation Rules

### Shipment Creation

| Field | Rules |
|-------|-------|
| Recipient Name | Required, non-empty string |
| Recipient Phone | Required, Zambian format (+260XXXXXXXXX or 0XXXXXXXXX) |
| Origin City | Required, must exist in city list |
| Destination City | Required, must exist in city list, must differ from origin |
| Description | Required, minimum 3 characters |

### Password Change

| Field | Rules |
|-------|-------|
| Current Password | Required |
| New Password | Required, minimum 6 characters |
| Confirm Password | Required, must match new password |

---

## Routing

### Protected Routes

All routes except login/register are protected via `ProtectedRoute` component:

```
/dashboard          → Dashboard
/shipments          → Shipments List
/shipments/new      → Create Shipment
/shipments/:id      → Shipment Detail
/deliveries         → Deliveries List
/deliveries/:id     → Delivery Detail
/account            → Account Settings
```

---

## Testing

### Test Coverage

- **Shipments.test.tsx**: 8 integration tests
  - Data loading and display
  - Search and filter functionality
  - Pagination
  - Error handling
  - Empty states

- **CreateShipment.test.tsx**: 8 integration tests
  - Form rendering
  - Field validation
  - Phone format validation
  - Form submission
  - API error handling

- **formatters.test.ts**: 15+ unit tests
  - Date formatting
  - Phone formatting
  - Currency formatting
  - Status color mapping
  - Text truncation

- **useDebounce.test.ts**: 7 unit tests
  - Debounce functionality
  - Custom delays
  - Rapid value changes
  - Multiple data types

### Running Tests

```bash
npm run test              # Run all tests
npm run test:watch       # Watch mode
npm run test:coverage    # Coverage report
```

### Test Organization

- Component tests in `src/pages/*.test.tsx`
- Utility tests in `src/utils/*.test.ts`
- Hook tests in `src/hooks/*.test.ts`
- Mocked API calls and stores
- No snapshot tests

---

## Performance Optimization

### Code Splitting
- Pages lazy-loaded with `React.lazy()`
- Fallback loading component during import

### Memoization
- Status color calculations cached
- Filter functions optimized

### State Management
- Zustand for minimal bundle impact
- Selective persistence to localStorage

### Form Optimization
- Real-time validation without debounce
- Error clearing on input change
- Disabled submit button during loading

---

## Accessibility Features

- Semantic HTML tags
- ARIA labels on forms
- Alert roles on notifications
- Keyboard navigation support
- Proper heading hierarchy
- Color contrasts meet WCAG standards

---

## Future Enhancements

1. **Real-time Updates**
   - WebSocket integration for live shipment updates
   - Push notifications

2. **Export Functionality**
   - CSV export for shipments/deliveries
   - PDF generation for documents

3. **Advanced Filtering**
   - Date range picker
   - Multi-select status filter
   - Saved filter preferences

4. **Analytics**
   - Shipment trends chart
   - Delivery performance metrics
   - Revenue dashboards

5. **Mobile App**
   - React Native version
   - Offline-first functionality

---

## Troubleshooting

### Common Issues

**API requests returning 401**
- Check JWT token in auth store
- Verify token hasn't expired
- Clear localStorage and re-login

**Forms not submitting**
- Check browser console for validation errors
- Verify required fields are filled
- Check API endpoint is correct

**Data not updating**
- Trigger manual refetch with custom hook
- Clear Zustand store state
- Check network tab for API errors

---

## Contributing

When adding new features:
1. Follow existing code style and patterns
2. Add tests for new functionality
3. Update this documentation
4. Use TypeScript for type safety
5. Implement proper error handling
6. Add loading/empty states

---

## Resources

- [React Router Documentation](https://reactrouter.com/)
- [Zustand Store Guide](https://github.com/pmndrs/zustand)
- [Tailwind CSS](https://tailwindcss.com/)
- [Vitest Testing Framework](https://vitest.dev/)

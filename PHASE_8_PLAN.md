# Phase 8: Reporting & Analytics — Implementation Plan

**Status**: Planning Complete  
**Target**: Reporting dashboard, Analytics dashboard, Export utilities, Charts, Filtering  
**Branch**: phase-8-reporting-analytics  
**Worktree**: c:\Users\dms\Desktop\ZAMtrack\.worktrees\phase-8-reporting-analytics

## Overview

Phase 8 implements a comprehensive reporting and analytics system for the ZamTrack platform. This includes:
- Real-time analytics dashboards with key metrics and trend charts
- Predefined and custom reports with date range filtering
- Multi-format export capabilities (CSV, PDF, PNG)
- Reusable filter components for data exploration
- 15+ integration and unit tests

The backend provides analytics endpoints at:
- `GET /api/v1/analytics/shipments/` - Shipment metrics and trends
- `GET /api/v1/analytics/deliveries/` - Delivery metrics and trends

---

## Implementation Steps

### 1. Install Charting and Export Dependencies

**What to do**: Add Recharts, jsPDF, html2canvas, and ensure date-fns is installed. These provide chart rendering, PDF generation, and canvas-to-image conversion.

**Files to modify**: `frontend/package.json`

**Verification**: 
```
cd frontend
npm install
npm run build
```
Expected: No errors, all dependencies installed, build succeeds.

**Rationale**: Recharts is lightweight and responsive; jsPDF + html2canvas handle PDF export; date-fns already in package.json from Phase 7.

---

### 2. Create Zustand Filter Store

**What to do**: Create `frontend/src/stores/filterStore.ts` with Zustand store managing:
- selectedDateRange: { from: Date, to: Date }
- selectedStatus: string[] (shipment/delivery status)
- selectedCity: string[] (Zambian cities)
- selectedCourier: string[] (courier names)
- Methods: setDateRange(), setStatus(), setCity(), setCourier(), resetFilters()

**Files to create**: `frontend/src/stores/filterStore.ts`

**Files to modify**: `frontend/src/stores/index.ts` (export filterStore)

**Verification**:
```
npm run test -- src/stores/filterStore
```
Expected: Store state initializes, all setters work, resetFilters clears state.

**Pattern**: Follow `shipmentsStore.ts` structure (persist middleware optional for filter preferences).

---

### 3. Create Reusable FilterPanel Component

**What to do**: Build `frontend/src/components/FilterPanel.tsx` (200-250 lines) with:
- Date range picker (start date, end date inputs using date-fns)
- Multi-select dropdown for Status (pending, in-transit, delivered, failed)
- Multi-select dropdown for Cities (populated from constants, e.g., Lusaka, Livingstone, etc.)
- Multi-select dropdown for Couriers (optional, populated dynamically or from API)
- Apply button: triggers callback with selected filters
- Clear button: resets all to defaults
- Mobile-responsive grid layout (Tailwind: grid-cols-1 md:grid-cols-2 lg:grid-cols-4)
- Uses FilterPanel from stores/filterStore for state management

**Files to create**: `frontend/src/components/FilterPanel.tsx`, `frontend/src/components/FilterPanel.test.tsx`

**Files to modify**: `frontend/src/components/index.ts` (export FilterPanel)

**Verification**:
```
npm run test -- src/components/FilterPanel
```
Expected: Renders with all controls, onChange handlers work, Apply/Clear buttons trigger callbacks.

**Pattern**: Similar to existing Input/Dropdown components; use Tailwind for layout, existing Button/Dropdown from Phase 6.

---

### 4. Create Chart Components (BarChart, PieChart, LineChart)

**What to do**: Create three reusable, responsive chart components in `frontend/src/components/charts/`:

#### BarChart.tsx
- Props: title, data: { name, value }[], xKey, yKey
- Uses Recharts BarChart, responsive container
- Includes X/Y axis labels, legend, tooltip
- Mobile: stacked on small screens, grid on medium+

#### PieChart.tsx
- Props: title, data: { name, value }[], colors (optional)
- Responsive pie/donut chart with legend
- Tooltip shows percentage and count

#### LineChart.tsx
- Props: title, data: { date, value }[], lineColor (optional)
- Time-series data, X-axis shows dates (formatted), Y-axis numeric
- Tooltip shows date and value

All three:
- Responsive container (height 300-400px)
- Styled with Tailwind and Recharts built-in colors
- Error boundary: show fallback if data is invalid
- Accepts className for custom styling

**Files to create**: 
- `frontend/src/components/charts/BarChart.tsx`
- `frontend/src/components/charts/PieChart.tsx`
- `frontend/src/components/charts/LineChart.tsx`
- `frontend/src/components/charts/index.ts`
- Tests for each: `frontend/src/components/charts/*.test.tsx`

**Files to modify**: `frontend/src/components/index.ts` (export charts)

**Verification**:
```
npm run test -- src/components/charts
```
Expected: Each chart renders with sample data, responsive on resize, tooltip appears on hover.

---

### 5. Create Export Utilities

**What to do**: Create `frontend/src/utils/exportUtils.ts` with three functions:

#### exportToCSV(data, filename)
- Accepts array of objects
- Converts to CSV format (headers + rows)
- Handles escaping (quotes, commas in values)
- Triggers browser download

#### exportToPDF(htmlElement, filename)
- Uses html2canvas to capture element as image
- Uses jsPDF to create PDF
- Maintains element's styling and layout
- Adds timestamp to PDF metadata
- Handles page break for large content

#### exportChartAsPNG(chartRef, filename)
- Uses Recharts built-in export (ResponsiveContainer has ref)
- Or uses html2canvas if ref-based export unavailable
- Saves as PNG with timestamp in filename

**Files to create**: `frontend/src/utils/exportUtils.ts`, `frontend/src/utils/exportUtils.test.ts`

**Verification**:
```
npm run test -- src/utils/exportUtils
```
Expected: CSV export creates valid file, PDF and PNG exports handle elements correctly, filenames include timestamps.

---

### 6. Implement Analytics Dashboard Page

**What to do**: Create `frontend/src/pages/Analytics.tsx` (350-400 lines) with:

**Sections**:
1. **Header**: Title, Date Range Filter (from FilterPanel)
2. **Key Metrics Cards** (4 cards in 2x2 grid on mobile, 4 columns on desktop):
   - Total Shipments (from analytics endpoint)
   - In-Transit Count
   - Delivered Count
   - Pending Count
   - Each card shows current month total + % change from last month

3. **Charts**:
   - Shipments by Status (PieChart): segments for pending, in-transit, delivered, failed
   - Shipment Trends (LineChart): daily count over selected date range
   - Top Delivery Routes (BarChart): top 10 origin-destination pairs

4. **Data Fetching**:
   - GET /api/v1/analytics/shipments/ with params: ?from_date=&to_date=
   - GET /api/v1/analytics/deliveries/ with params: ?from_date=&to_date=
   - Use useApi hook for state management

5. **UX**:
   - Loading spinner while fetching
   - Error alert with retry button
   - Empty state if no data for selected range
   - Charts responsive and mobile-friendly

**Files to create**: `frontend/src/pages/Analytics.tsx`, `frontend/src/pages/Analytics.test.tsx`

**Files to modify**: 
- `frontend/src/App.tsx` (add route `/analytics`)
- `frontend/src/layouts/MainLayout.tsx` (add "Analytics" link in navigation)

**Verification**:
```
npm run test -- src/pages/Analytics
```
Expected: Page renders with 4 metrics cards, 3 charts, filter controls; API calls on mount; data updates on filter change.

---

### 7. Implement Reports Page

**What to do**: Create `frontend/src/pages/Reports.tsx` (300-350 lines) with:

**Sections**:
1. **Report Type Selector** (3 radio buttons or card selection):
   - Daily Report: 24-hour snapshot
   - Weekly Report: 7-day aggregate
   - Monthly Report: 30-day aggregate
   - Custom Range: date picker (from, to)

2. **Preview Table**:
   - Rows: each shipment/delivery in selected range
   - Columns: ID, Status, Origin, Destination, Courier, Date, Count
   - Sort: by date descending
   - Pagination: 10 rows per page

3. **Export Buttons** (bottom of page):
   - Export as CSV: calls exportToCSV(previewData, `report_${reportType}_${date}.csv`)
   - Export as PDF: calls exportToPDF(element, `report_${reportType}_${date}.pdf`)

4. **Data Fetching**:
   - Calls same analytics endpoints as Analytics page
   - Aggregates by report type (last 24h, last 7d, last 30d, or custom)

**Files to create**: `frontend/src/pages/Reports.tsx`, `frontend/src/pages/Reports.test.tsx`

**Files to modify**: 
- `frontend/src/App.tsx` (add route `/reports`)
- `frontend/src/layouts/MainLayout.tsx` (add "Reports" link in navigation)

**Verification**:
```
npm run test -- src/pages/Reports
```
Expected: Page renders with report selector, preview table shows data, export buttons download files in correct format.

---

### 8. Add Navigation Links

**What to do**: Update navigation to include Analytics and Reports.

**Files to modify**: 
- `frontend/src/layouts/MainLayout.tsx`: Add `<NavLink to="/analytics">Analytics</NavLink>` and `<NavLink to="/reports">Reports</NavLink>` in navigation menu

**Verification**:
```
npm run dev
```
Navigate to pages via UI; ensure links appear in sidebar/header and routes work.

---

### 9. Write 15+ Integration and Unit Tests

**What to do**: Create comprehensive test suite (target 70%+ coverage for new code):

**Test files** (8-10 files, 15+ tests total):
1. `src/stores/filterStore.test.ts` (3-4 tests): state initialization, setters, resetFilters
2. `src/components/FilterPanel.test.tsx` (3 tests): render, onChange callbacks, Apply/Clear buttons
3. `src/components/charts/BarChart.test.tsx` (2 tests): render with data, responsive on resize
4. `src/components/charts/PieChart.test.tsx` (2 tests): render with data, legend and tooltip
5. `src/components/charts/LineChart.test.tsx` (2 tests): render time-series data, format dates on X-axis
6. `src/utils/exportUtils.test.ts` (3 tests): CSV format, PDF generation, PNG export
7. `src/pages/Analytics.test.tsx` (3 tests): render metrics, fetch API on mount, update on filter change
8. `src/pages/Reports.test.tsx` (3 tests): render report selector, preview table, export downloads

**Test patterns**:
- Mock API calls with vi.mock and return sample data
- Mock Recharts components if needed (or render real ones if fast)
- Use userEvent for interactions
- Test accessibility (labels, ARIA roles)
- Test error states (API failure, invalid data)

**Files to create/modify**: Listed above in each step (each file has .test.tsx/.test.ts)

**Verification**:
```
npm run test
npm run test:coverage
```
Expected: All 15+ tests pass, coverage >70% for new code (src/stores/filterStore, src/components/charts, src/utils/exportUtils, src/pages/Analytics, src/pages/Reports).

---

### 10. Create Frontend Analytics Documentation

**What to do**: Create `frontend/ANALYTICS.md` (500-600 words) documenting:

**Sections**:
1. **Overview**: What Analytics and Reports pages do
2. **APIs Used**: 
   - GET /api/v1/analytics/shipments/
   - GET /api/v1/analytics/deliveries/
   - Request/response formats
3. **Components**:
   - FilterPanel: usage, props, state management
   - BarChart, PieChart, LineChart: props, data format
4. **Stores**: filterStore structure and usage
5. **Export Functions**: exportToCSV, exportToPDF, exportChartAsPNG examples
6. **Pages**:
   - Analytics: layout, metrics, charts, usage
   - Reports: report types, preview table, export
7. **Testing**: Test file locations, test data examples
8. **Future Enhancements**: 
   - Custom date range UI improvements
   - Real-time analytics subscriptions
   - Advanced filtering (status transitions, geolocation heatmaps)
   - Report scheduling and email delivery

**Files to create**: `frontend/ANALYTICS.md`

**Verification**:
```
Verify file exists, is readable, and covers all sections listed above.
```

---

## Build and Test Verification

After all steps complete, run full verification:

```bash
cd frontend
npm run lint
npm run type-check
npm run test
npm run test:coverage
npm run build
```

**Expected outcomes**:
- No lint errors
- No TypeScript errors
- All tests pass (15+ tests)
- Coverage >70% for new code
- Build completes successfully
- dist/ folder contains optimized bundle

---

## Deliverables Summary

### Code Files Created (11)
- `frontend/src/stores/filterStore.ts` — Zustand filter state management
- `frontend/src/components/FilterPanel.tsx` — Reusable filter UI
- `frontend/src/components/charts/BarChart.tsx` — Bar chart component
- `frontend/src/components/charts/PieChart.tsx` — Pie chart component
- `frontend/src/components/charts/LineChart.tsx` — Line chart component
- `frontend/src/components/charts/index.ts` — Chart exports
- `frontend/src/utils/exportUtils.ts` — Export utilities (CSV, PDF, PNG)
- `frontend/src/pages/Analytics.tsx` — Analytics dashboard page
- `frontend/src/pages/Reports.tsx` — Reports page
- `frontend/ANALYTICS.md` — Documentation

### Code Files Modified (3)
- `frontend/package.json` — Add dependencies (Recharts, jsPDF, html2canvas)
- `frontend/src/App.tsx` — Add /analytics and /reports routes
- `frontend/src/layouts/MainLayout.tsx` — Add navigation links

### Test Files Created (8+)
- `frontend/src/stores/filterStore.test.ts`
- `frontend/src/components/FilterPanel.test.tsx`
- `frontend/src/components/charts/BarChart.test.tsx`
- `frontend/src/components/charts/PieChart.test.tsx`
- `frontend/src/components/charts/LineChart.test.tsx`
- `frontend/src/utils/exportUtils.test.ts`
- `frontend/src/pages/Analytics.test.tsx`
- `frontend/src/pages/Reports.test.tsx`

### Dependencies Added (3)
- `recharts` — Responsive charting library
- `jspdf` — PDF generation
- `html2canvas` — Element-to-image conversion

**Total Coverage**: 15+ tests, >70% code coverage  
**Estimated Lines of Code**: ~2000-2500 (components + tests + utilities)

---

## Implementation Order & Dependencies

1. **Dependencies** ← No dependencies
2. **Filter Store** ← Needs: (1) Dependencies
3. **Chart Components** ← Needs: (1) Dependencies
4. **Export Utilities** ← Needs: (1) Dependencies + (3) Chart Components
5. **FilterPanel Component** ← Needs: (2) Filter Store
6. **Analytics Page** ← Needs: (3) Chart Components + (5) FilterPanel + (4) Export Utilities
7. **Reports Page** ← Needs: (4) Export Utilities
8. **Navigation & Routes** ← Needs: (6) Analytics Page + (7) Reports Page
9. **Tests** ← Run after each module; full suite after (8)
10. **Documentation** ← Run last, after all code complete

---

## Notes

- **API Assumptions**: Backend provides `/api/v1/analytics/shipments/` and `/api/v1/analytics/deliveries/` endpoints. If not available, mock in tests and document required backend setup.
- **Date Formats**: Use date-fns for all date operations; display in `DD MMM YYYY` format (e.g., "12 Dec 2024").
- **Mobile First**: All charts and components tested and styled for mobile, tablet, and desktop.
- **Error Handling**: Every API call has error boundary; failed requests show user-friendly error message with retry option.
- **TypeScript**: Strict mode; all components and utilities fully typed.
- **Testing**: Use Vitest + React Testing Library; mock API calls; test user interactions.
- **Performance**: Charts render efficiently; large datasets paginated or aggregated; no blocking operations.
- **Accessibility**: All interactive elements keyboard-navigable; labels for form inputs; color contrast compliant.

---

## Completed Exploration

**Phase 7 State Verified**:
- ✅ 7 pages built (Dashboard, Shipments, ShipmentDetail, CreateShipment, Deliveries, DeliveryDetail, Account)
- ✅ Zustand stores (authStore, shipmentsStore, deliveriesStore)
- ✅ Reusable components (Button, Input, Card, Badge, etc.)
- ✅ API client with JWT injection
- ✅ Routing with protected routes
- ✅ Testing infrastructure (Vitest + React Testing Library)
- ✅ Tailwind styling and responsive design

**Phase 8 Readiness**:
- ✅ Chart libraries available and compatible
- ✅ Export libraries compatible with React
- ✅ State management pattern established (Zustand)
- ✅ Component patterns consistent
- ✅ Testing patterns proven
- ✅ Build/test commands confirmed

**No Blockers**: All dependencies available, no conflicts, backend analytics endpoints assumed present (verify during implementation if needed).

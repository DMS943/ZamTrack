# Analytics & Reporting Module Documentation

## Overview

Phase 8 introduces comprehensive analytics and reporting capabilities to ZamTrack. The module provides:

- **Analytics Dashboard**: Real-time visualization of shipments, deliveries, and business metrics
- **Reports Page**: Predefined reports for different business intelligence needs
- **Chart Components**: Reusable, responsive charts using Recharts
- **Export Functionality**: Export data as CSV, PDF, PNG, or SVG
- **Advanced Filters**: Flexible filtering system for analytics and reports
- **Filter State Management**: Persistent filter state using Zustand

## Features

### 1. Analytics Dashboard (`pages/Analytics.tsx`)

The analytics dashboard provides an overview of key business metrics and trends.

#### Key Metrics
- **Total Shipments**: Count of all shipments in the selected period
- **Delivered %**: Percentage of successfully delivered shipments
- **Avg Delivery Time**: Average time (in hours) for delivery completion
- **Revenue**: Total revenue generated in the period

#### Charts
- **Shipment Volume**: Bar chart showing daily shipment count
- **Delivery Status Breakdown**: Pie chart showing distribution by status
- **Delivery Timeline**: Line chart showing delivery trends over time

#### API Integration
```typescript
GET /api/v1/analytics/shipments/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
GET /api/v1/analytics/deliveries/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
```

### 2. Reports Page (`pages/Reports.tsx`)

Generates predefined business reports with customizable date ranges.

#### Available Reports
- **Daily Summary**: Day-by-day breakdown of shipments and deliveries
- **Weekly Performance**: Weekly metrics and performance indicators
- **Monthly Revenue**: Monthly financial summary and trends

#### Features
- Date range picker with validation
- Report preview in table format
- Multi-format export (CSV, PDF)
- Summary metrics display
- Empty state handling

#### API Integration
```typescript
GET /api/v1/reports/{report_type}/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
```

### 3. Chart Components

#### BarChartComponent
Renders responsive bar charts for categorical data comparison.

```typescript
<BarChartComponent
  data={[
    { date: '2024-01-01', count: 10 },
    { date: '2024-01-02', count: 15 },
  ]}
  dataKey="count"
  xAxisKey="date"
  title="Shipment Volume"
  color="#3b82f6"
  showExport={true}
  height={300}
/>
```

#### PieChartComponent
Renders pie charts for showing composition and percentages.

```typescript
<PieChartComponent
  data={[
    { name: 'Delivered', value: 50 },
    { name: 'In Transit', value: 30 },
    { name: 'Pending', value: 20 },
  ]}
  nameKey="name"
  valueKey="value"
  title="Delivery Status"
  showExport={true}
/>
```

#### LineChartComponent
Renders line charts for time-series data and trends.

```typescript
<LineChartComponent
  data={[
    { date: '2024-01-01', delivered: 50, in_transit: 30 },
    { date: '2024-01-02', delivered: 60, in_transit: 25 },
  ]}
  dataKeys={['delivered', 'in_transit']}
  xAxisKey="date"
  title="Delivery Trends"
  colors={['#10b981', '#f59e0b']}
  height={400}
/>
```

### 4. Export Utilities (`utils/export.ts`)

#### exportToCSV(data, filename)
Exports array of objects as a valid CSV file.

```typescript
const data = [
  { id: '1', name: 'Shipment A', status: 'delivered' },
  { id: '2', name: 'Shipment B', status: 'pending' },
];
exportToCSV(data, 'shipments-report');
```

**Features:**
- Proper field quoting
- Escapes internal quotes
- Handles null/undefined values
- Valid CSV format

#### exportToPDF(element, filename, title)
Generates PDF from HTML element using jsPDF and html2canvas.

```typescript
const tableElement = document.getElementById('report-table');
await exportToPDF(tableElement, 'report', 'Monthly Report');
```

**Features:**
- Includes title and timestamp
- Handles large tables
- Cross-browser compatible
- Proper error handling

#### exportChartAsPNG(canvasElement, filename)
Exports Recharts canvas as PNG image.

```typescript
const canvas = chartRef.current?.querySelector('canvas');
if (canvas) {
  exportChartAsPNG(canvas, 'shipment-volume-chart');
}
```

#### exportChartAsSVG(svgElement, filename)
Exports SVG element for vector graphics.

```typescript
const svg = chartRef.current?.querySelector('svg');
if (svg) {
  exportChartAsSVG(svg, 'chart');
}
```

### 5. FilterPanel Component

Reusable filter interface with multiple filter options.

```typescript
<FilterPanel
  onApply={() => fetchAnalytics()}
  onReset={() => clearFilters()}
  showCourierFilter={true}
  couriers={couriersList}
/>
```

#### Filter Options
- **Date Range**: Start and end date picker
- **Status**: Multi-select (pending, in_transit, delivered, failed)
- **City/Province**: All 10 Zambian provinces
- **Courier**: Optional courier filter

#### Features
- Collapsible/expandable UI
- Apply and Clear buttons
- State persistence via Zustand

### 6. Filter State Management (`stores/filterStore.ts`)

Zustand-based store for managing filter state across the application.

```typescript
import { useFilterStore } from '@store/filterStore';

// In component
const {
  selectedDateRange,
  selectedStatus,
  selectedCity,
  setDateRange,
  setStatus,
  setCity,
  resetFilters,
  applyFilters,
} = useFilterStore();
```

#### Store Methods
- `setDateRange(start, end)`: Update date range
- `setStatus(statuses)`: Update status filter
- `setCity(cities)`: Update city filter
- `setCourier(couriers)`: Update courier filter
- `updateFilter(key, value)`: Update any filter
- `applyFilters(filters)`: Apply multiple filters at once
- `resetFilters()`: Clear all filters to defaults

## Chart Library: Recharts

**Why Recharts?**
- Lightweight React components
- Responsive and mobile-friendly
- Easy to customize
- No external dependencies (SVG-based)
- Great accessibility support
- Simple API for common chart types

**Installation:**
```bash
npm install recharts
```

**Common Limitations:**
- Not suitable for very large datasets (10,000+ data points)
- Limited 3D chart support
- Some advanced customizations require custom components

## Export Options & Limitations

### CSV Export
- **Format**: RFC 4180 compliant
- **Limitations**: Large datasets (>100K rows) may be slow
- **Browser Support**: All modern browsers
- **File Size**: Smaller than other formats

### PDF Export
- **Format**: Adobe PDF
- **Limitations**: HTML rendering may differ from original
- **Browser Support**: All modern browsers
- **Features**: Title, timestamp, page breaks for large content
- **Dependencies**: jsPDF + html2canvas

### PNG Export
- **Format**: Raster image (PNG)
- **Limitations**: Large charts may have quality issues
- **Browser Support**: All modern browsers
- **Use Case**: Sharing charts in emails/presentations

### SVG Export
- **Format**: Vector graphics (SVG)
- **Limitations**: Not all browsers support direct download
- **Browser Support**: All modern browsers
- **Use Case**: Further editing, scaling without quality loss

## Date Range Validation

Date ranges are validated before API requests:

```typescript
const validateDateRange = (): boolean => {
  const start = parseISO(startDate);
  const end = parseISO(endDate);

  if (start > end) {
    setError('Start date must be before end date');
    return false;
  }
  return true;
};
```

## Loading & Error States

All pages handle three states:

```typescript
if (loading) {
  return <LoadingSpinner message="Loading analytics..." />;
}

if (error) {
  return <Alert variant="error" title="Error" message={error} />;
}

return <div>{/* Content */}</div>;
```

## Responsive Design

All components are mobile-friendly:
- Charts adjust to screen size
- Filters adapt to mobile layout
- Tables have horizontal scroll on mobile
- Touch-friendly buttons and inputs

## Backend Analytics API Requirements

The backend should provide these endpoints:

### GET /api/v1/analytics/shipments/

```json
{
  "total_shipments": 100,
  "delivered_count": 85,
  "average_delivery_time": 24.5,
  "total_revenue": 5000.00,
  "shipment_volume": [
    { "date": "2024-01-01", "count": 10 },
    { "date": "2024-01-02", "count": 15 }
  ],
  "delivery_status": [
    { "status": "delivered", "count": 85 },
    { "status": "in_transit", "count": 10 },
    { "status": "pending", "count": 5 }
  ],
  "delivery_timeline": [
    { "date": "2024-01-01", "delivered": 10, "in_transit": 5, "pending": 2 }
  ]
}
```

### GET /api/v1/analytics/deliveries/

Similar structure with delivery-specific metrics.

### GET /api/v1/reports/{report_type}/

```json
{
  "title": "Daily Summary Report",
  "date_range": {
    "start": "2024-01-01",
    "end": "2024-01-31"
  },
  "summary": {
    "total_shipments": 100,
    "total_revenue": 5000.00
  },
  "data": [
    {
      "date": "2024-01-01",
      "shipments": 10,
      "delivered": 8,
      "in_transit": 1,
      "pending": 1
    }
  ]
}
```

## Testing

The module includes 15+ tests covering:

```bash
npm test
```

**Test Coverage:**
- Filter store state management
- Export functions (CSV, PDF, PNG, SVG)
- Chart component rendering with mock data
- Report page data fetching and error handling
- Date range validation
- Filter panel interactions
- Empty state handling

## Routing

New routes added in Phase 8:

- `/analytics` - Analytics Dashboard
- `/reports` - Reports Page

## Navigation

Updated MainLayout includes links to:
- Analytics
- Reports

## Usage Example

```typescript
// In Analytics Dashboard
import { useFilterStore } from '@store/filterStore';
import { analyticsApi } from '@api/apiClient';
import { BarChartComponent } from '@components/charts/BarChartComponent';

export const Analytics = () => {
  const { selectedDateRange } = useFilterStore();
  const [data, setData] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      const response = await analyticsApi.getShipmentsAnalytics({
        start_date: formatISO(selectedDateRange.start),
        end_date: formatISO(selectedDateRange.end),
      });
      setData(response.shipment_volume);
    };

    fetchData();
  }, [selectedDateRange]);

  return (
    <BarChartComponent
      data={data}
      dataKey="count"
      xAxisKey="date"
      title="Shipment Volume"
    />
  );
};
```

## Best Practices

1. **Always validate date ranges** before API calls
2. **Use useFilterStore for consistency** across pages
3. **Provide meaningful titles** for exports
4. **Handle loading states** with LoadingSpinner
5. **Show error messages** when API calls fail
6. **Test with real data** before deployment
7. **Optimize chart data** - limit to reasonable time ranges
8. **Use appropriate chart types** for your data
9. **Provide export options** for all data
10. **Test responsiveness** on mobile devices

## Performance Considerations

- Limit analytics queries to 90-day periods for large datasets
- Paginate reports with 1000+ rows
- Cache chart data where appropriate
- Lazy-load chart components
- Use virtualization for large tables

## Future Enhancements

- Real-time dashboard updates with WebSockets
- Advanced filtering with saved presets
- Scheduled report generation and email delivery
- Custom report builder
- Data drill-down capabilities
- Comparative period analysis
- Predictive analytics
- Data export scheduling

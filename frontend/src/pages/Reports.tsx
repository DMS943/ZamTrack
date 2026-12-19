import React, { useState, useRef } from 'react';
import { formatISO, parseISO } from 'date-fns';
import { reportsApi } from '@api/apiClient';
import { LoadingSpinner } from '@components/LoadingSpinner';
import { Alert } from '@components/Alert';
import { exportToCSV, exportToPDF } from '@utils/export';

interface ReportData {
  title: string;
  date_range: {
    start: string;
    end: string;
  };
  data: Array<Record<string, any>>;
  summary?: Record<string, any>;
}

const REPORT_TYPES = [
  {
    value: 'daily_summary',
    label: 'Daily Summary',
    description: 'Daily shipment and delivery summary',
  },
  {
    value: 'weekly_performance',
    label: 'Weekly Performance',
    description: 'Weekly performance metrics and trends',
  },
  {
    value: 'monthly_revenue',
    label: 'Monthly Revenue',
    description: 'Monthly revenue and financial summary',
  },
];

export const Reports: React.FC = () => {
  const [selectedReport, setSelectedReport] = useState('daily_summary');
  const [startDate, setStartDate] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 30);
    return formatISO(d, { representation: 'date' });
  });
  const [endDate, setEndDate] = useState(() =>
    formatISO(new Date(), { representation: 'date' })
  );

  const [reportData, setReportData] = useState<ReportData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const tableRef = useRef<HTMLDivElement>(null);

  const validateDateRange = (): boolean => {
    const start = parseISO(startDate);
    const end = parseISO(endDate);

    if (start > end) {
      setError('Start date must be before end date');
      return false;
    }

    return true;
  };

  const handleGenerateReport = async () => {
    if (!validateDateRange()) {
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const response = await reportsApi.getReport(selectedReport, {
        start_date: startDate,
        end_date: endDate,
      });

      setReportData(response);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to generate report';
      setError(errorMessage);
      setReportData(null);
    } finally {
      setLoading(false);
    }
  };

  const handleExportCSV = () => {
    if (!reportData || !reportData.data) {
      return;
    }

    const filename = `${selectedReport}_${startDate}_to_${endDate}`;
    exportToCSV(reportData.data, filename);
  };

  const handleExportPDF = async () => {
    if (!tableRef.current) {
      return;
    }

    try {
      const filename = `${selectedReport}_${startDate}_to_${endDate}`;
      await exportToPDF(tableRef.current, filename, reportData?.title);
    } catch (err) {
      setError('Failed to export PDF');
    }
  };

  const selectedReportType = REPORT_TYPES.find((r) => r.value === selectedReport);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-lg shadow-md p-6 text-white">
        <h1 className="text-3xl font-bold mb-2">Reports</h1>
        <p className="text-blue-100">Generate and export predefined business reports.</p>
      </div>

      {/* Error State */}
      {error && (
        <Alert variant="error" title="Report Error" message={error} dismissible />
      )}

      {/* Report Controls */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          {/* Report Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Report Type</label>
            <select
              value={selectedReport}
              onChange={(e) => setSelectedReport(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {REPORT_TYPES.map((type) => (
                <option key={type.value} value={type.value}>
                  {type.label}
                </option>
              ))}
            </select>
            {selectedReportType && (
              <p className="text-sm text-gray-600 mt-1">{selectedReportType.description}</p>
            )}
          </div>

          {/* Start Date */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Start Date</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* End Date */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">End Date</label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Generate Button */}
          <div className="flex flex-col justify-end">
            <button
              onClick={handleGenerateReport}
              disabled={loading}
              className="px-4 py-2 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition-colors"
            >
              {loading ? 'Generating...' : 'Generate'}
            </button>
          </div>
        </div>
      </div>

      {/* Loading State */}
      {loading && <LoadingSpinner message="Generating report..." />}

      {/* Report Preview */}
      {reportData && (
        <div className="bg-white rounded-lg shadow p-6">
          {/* Report Header */}
          <div className="mb-6 pb-4 border-b">
            <h2 className="text-2xl font-bold text-gray-900">{reportData.title}</h2>
            <p className="text-gray-600 mt-1">
              Period: {reportData.date_range.start} to {reportData.date_range.end}
            </p>
            {reportData.summary && (
              <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4">
                {Object.entries(reportData.summary).map(([key, value]) => (
                  <div key={key} className="p-3 bg-gray-50 rounded">
                    <p className="text-sm text-gray-600 capitalize">{key.replace(/_/g, ' ')}</p>
                    <p className="text-lg font-semibold text-gray-900">{String(value)}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Export Buttons */}
          <div className="mb-6 flex gap-3">
            <button
              onClick={handleExportCSV}
              className="px-4 py-2 bg-green-50 text-green-600 font-medium rounded-lg hover:bg-green-100 transition-colors"
            >
              Export CSV
            </button>
            <button
              onClick={handleExportPDF}
              className="px-4 py-2 bg-red-50 text-red-600 font-medium rounded-lg hover:bg-red-100 transition-colors"
            >
              Export PDF
            </button>
          </div>

          {/* Table Preview */}
          <div
            ref={tableRef}
            className="overflow-x-auto"
            data-testid="report-table"
          >
            <table className="w-full text-sm text-left text-gray-600">
              <thead className="text-xs text-gray-900 bg-gray-100 font-semibold">
                <tr>
                  {reportData.data.length > 0 &&
                    Object.keys(reportData.data[0]).map((key) => (
                      <th key={key} className="px-4 py-3 capitalize">
                        {key.replace(/_/g, ' ')}
                      </th>
                    ))}
                </tr>
              </thead>
              <tbody>
                {reportData.data.length > 0 ? (
                  reportData.data.map((row, idx) => (
                    <tr key={idx} className="border-b hover:bg-gray-50">
                      {Object.values(row).map((value, colIdx) => (
                        <td key={colIdx} className="px-4 py-3">
                          {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                        </td>
                      ))}
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={10} className="px-4 py-8 text-center text-gray-500">
                      No data available for this report.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Empty State */}
      {!reportData && !loading && (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-600 text-lg">Select report parameters and click Generate to view the report.</p>
        </div>
      )}
    </div>
  );
};

export default Reports;

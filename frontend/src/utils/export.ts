import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';

/**
 * Convert table data to CSV format
 * @param data Array of objects to convert to CSV
 * @param filename Name of the file to download
 */
export const exportToCSV = (data: Array<Record<string, any>>, filename: string): void => {
  if (!data || data.length === 0) {
    console.warn('No data to export');
    return;
  }

  // Get headers from first object
  const headers = Object.keys(data[0]);
  
  // Create CSV content
  const csvContent = [
    // Header row with quoted fields
    headers.map(header => `"${header}"`).join(','),
    // Data rows with proper escaping and quoting
    ...data.map(row =>
      headers.map(header => {
        const value = row[header];
        // Handle null/undefined
        if (value === null || value === undefined) {
          return '""';
        }
        // Convert to string and escape quotes
        const stringValue = String(value).replace(/"/g, '""');
        // Quote the field
        return `"${stringValue}"`;
      }).join(',')
    ),
  ].join('\n');

  // Create blob and download
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);
  
  link.setAttribute('href', url);
  link.setAttribute('download', `${filename}.csv`);
  link.style.visibility = 'hidden';
  
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};

/**
 * Generate PDF from HTML element
 * @param element HTML element to convert to PDF
 * @param filename Name of the file to download
 * @param title Title to include in PDF
 */
export const exportToPDF = async (
  element: HTMLElement,
  filename: string,
  title?: string
): Promise<void> => {
  try {
    // Create canvas from HTML
    const canvas = await html2canvas(element, {
      scale: 2,
      useCORS: true,
      logging: false,
    });

    // Get image dimensions
    const imgData = canvas.toDataURL('image/png');
    const imgWidth = 210; // A4 width in mm
    const imgHeight = (canvas.height * imgWidth) / canvas.width;

    // Create PDF
    const pdf = new jsPDF('p', 'mm', 'a4');
    let yPosition = 10;

    // Add title if provided
    if (title) {
      pdf.setFontSize(14);
      pdf.text(title, 10, yPosition);
      yPosition += 10;
    }

    // Add timestamp
    pdf.setFontSize(10);
    pdf.text(`Generated: ${new Date().toLocaleString()}`, 10, yPosition);
    yPosition += 5;

    // Add image
    pdf.addImage(imgData, 'PNG', 10, yPosition, imgWidth - 20, imgHeight);

    // Save PDF
    pdf.save(`${filename}.pdf`);
  } catch (error) {
    console.error('Error generating PDF:', error);
    throw new Error('Failed to generate PDF');
  }
};

/**
 * Export chart as PNG image
 * @param canvasElement Canvas element from Recharts
 * @param filename Name of the file to download
 */
export const exportChartAsPNG = (canvasElement: HTMLCanvasElement, filename: string): void => {
  if (!canvasElement) {
    console.warn('No canvas element provided');
    return;
  }

  try {
    const link = document.createElement('a');
    link.href = canvasElement.toDataURL('image/png');
    link.download = `${filename}.png`;
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  } catch (error) {
    console.error('Error exporting chart:', error);
    throw new Error('Failed to export chart');
  }
};

/**
 * Export chart as SVG
 * @param svgElement SVG element from chart
 * @param filename Name of the file to download
 */
export const exportChartAsSVG = (svgElement: SVGElement, filename: string): void => {
  if (!svgElement) {
    console.warn('No SVG element provided');
    return;
  }

  try {
    const svgString = new XMLSerializer().serializeToString(svgElement);
    const blob = new Blob([svgString], { type: 'image/svg+xml;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `${filename}.svg`);
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  } catch (error) {
    console.error('Error exporting SVG:', error);
    throw new Error('Failed to export chart as SVG');
  }
};

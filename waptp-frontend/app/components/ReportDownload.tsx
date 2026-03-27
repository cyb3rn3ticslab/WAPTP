'use client';

import { useState } from 'react';
import Link from 'next/link';
import { DocumentIcon, DownloadIcon, ChevronLeftIcon } from '../../components/icons';

interface ReportDownloadProps {
  scanId: string;
}

export default function ReportDownload({ scanId }: ReportDownloadProps) {
  const [downloading, setDownloading] = useState<string | null>(null);

  const downloadReport = async (format: string) => {
    setDownloading(format);
    try {
      const response = await fetch(`/api/v1/reports/scan/${scanId}/${format}`);
      if (!response.ok) throw new Error('Download failed');
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `waptp-report-${scanId}.${format === 'markdown' ? 'md' : format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Download error:', error);
      alert('Failed to download report');
    } finally {
      setDownloading(null);
    }
  };

  const formats = [
    {
      id: 'json',
      name: 'JSON',
      description: 'Machine-readable format for integration',
      icon: <DocumentIcon className="h-8 w-8 text-blue-500" />,
    },
    {
      id: 'markdown',
      name: 'Markdown',
      description: 'Human-readable format for documentation',
      icon: <DocumentIcon className="h-8 w-8 text-gray-600" />,
    },
    {
      id: 'html',
      name: 'HTML',
      description: 'Styled report for web viewing',
      icon: <DocumentIcon className="h-8 w-8 text-orange-500" />,
    },
    {
      id: 'pdf',
      name: 'PDF',
      description: 'Professional report for clients',
      icon: <DocumentIcon className="h-8 w-8 text-red-500" />,
    },
  ];

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Download Report</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {formats.map((format) => (
          <button
            key={format.id}
            onClick={() => downloadReport(format.id)}
            disabled={downloading === format.id}
            className="flex items-center p-4 border rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50 text-left"
          >
            {format.icon}
            <div className="ml-4 flex-1">
              <div className="font-medium text-gray-900">{format.name}</div>
              <div className="text-sm text-gray-500">{format.description}</div>
            </div>
            {downloading === format.id ? (
              <div className="animate-spin h-5 w-5 border-2 border-primary-600 border-t-transparent rounded-full" />
            ) : (
              <DownloadIcon className="h-5 w-5 text-gray-400" />
            )}
          </button>
        ))}
      </div>
    </div>
  );
}

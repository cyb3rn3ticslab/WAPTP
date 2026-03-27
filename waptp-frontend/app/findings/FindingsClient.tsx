'use client';

import { useState, useEffect } from 'react';
import { BugIcon, ChevronLeftIcon, FilterIcon } from '../components/icons';

interface Finding {
  id: string;
  title: string;
  description: string;
  severity: string;
  confidence: string;
  url: string;
  parameter: string | null;
  method: string;
  module_name: string;
  owasp_category: string | null;
  cwe_id: string | null;
  created_at: string;
  ai_triage?: {
    is_false_positive: boolean;
    confidence: string;
  };
  manual_reviewed: boolean;
  manual_verdict: string | null;
}

export default function FindingsClient() {
  const [findings, setFindings] = useState<Finding[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState({
    severity: '',
    module: '',
    reviewed: '',
  });

  useEffect(() => {
    fetchFindings();
  }, []);

  const fetchFindings = async () => {
    try {
      const scansRes = await fetch('/api/v1/scans');
      const scans = await scansRes.json();
      
      const allFindings: Finding[] = [];
      for (const scan of scans) {
        const findingsRes = await fetch(`/api/v1/scans/${scan.id}/findings`);
        const scanFindings = await findingsRes.json();
        allFindings.push(...scanFindings);
      }
      
      setFindings(allFindings);
    } catch (error) {
      console.error('Error fetching findings:', error);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-600 text-white';
      case 'high': return 'bg-orange-500 text-white';
      case 'medium': return 'bg-yellow-500 text-black';
      case 'low': return 'bg-green-500 text-white';
      default: return 'bg-blue-500 text-white';
    }
  };

  const filteredFindings = findings.filter(f => {
    if (filter.severity && f.severity !== filter.severity) return false;
    if (filter.module && f.module_name !== filter.module) return false;
    if (filter.reviewed === 'reviewed' && !f.manual_reviewed) return false;
    if (filter.reviewed === 'unreviewed' && f.manual_reviewed) return false;
    return true;
  });

  const severityCounts = findings.reduce((acc, f) => {
    acc[f.severity] = (acc[f.severity] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <a href="/" className="text-gray-500 hover:text-gray-700 mr-4">
                <ChevronLeftIcon className="h-6 w-6" />
              </a>
              <BugIcon className="h-6 w-6 text-red-600 mr-2" />
              <h1 className="text-xl font-bold text-gray-900">Findings</h1>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats */}
        <div className="grid grid-cols-5 gap-4 mb-6">
          {['critical', 'high', 'medium', 'low', 'info'].map((sev) => (
            <div key={sev} className="bg-white rounded-lg shadow p-4 text-center">
              <div className={`inline-flex items-center justify-center w-12 h-12 rounded-full ${getSeverityColor(sev)} mb-2`}>
                <span className="text-lg font-bold">{severityCounts[sev] || 0}</span>
              </div>
              <div className="text-sm font-medium text-gray-600 capitalize">{sev}</div>
            </div>
          ))}
        </div>

        {/* Filters */}
        <div className="bg-white shadow rounded-lg p-4 mb-6">
          <div className="flex items-center space-x-4">
            <FilterIcon className="h-5 w-5 text-gray-400" />
            <select
              value={filter.severity}
              onChange={(e) => setFilter({ ...filter, severity: e.target.value })}
              className="rounded-md border-gray-300 text-sm"
            >
              <option value="">All Severities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
              <option value="info">Info</option>
            </select>
            <select
              value={filter.module}
              onChange={(e) => setFilter({ ...filter, module: e.target.value })}
              className="rounded-md border-gray-300 text-sm"
            >
              <option value="">All Modules</option>
              <option value="xss-scanner">XSS Scanner</option>
              <option value="sqli-scanner">SQLi Scanner</option>
            </select>
            <select
              value={filter.reviewed}
              onChange={(e) => setFilter({ ...filter, reviewed: e.target.value })}
              className="rounded-md border-gray-300 text-sm"
            >
              <option value="">All Status</option>
              <option value="reviewed">Reviewed</option>
              <option value="unreviewed">Unreviewed</option>
            </select>
          </div>
        </div>

        {/* Findings List */}
        {loading ? (
          <div className="text-center py-8 text-gray-500">Loading...</div>
        ) : filteredFindings.length === 0 ? (
          <div className="text-center py-12 bg-white rounded-lg shadow">
            <BugIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900">No findings</h3>
            <p className="text-gray-500">No vulnerabilities match your filters</p>
          </div>
        ) : (
          <div className="bg-white shadow rounded-lg overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Severity</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Title</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Location</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Module</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredFindings.map((finding) => (
                  <tr key={finding.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-semibold rounded ${getSeverityColor(finding.severity)}`}>
                        {finding.severity.toUpperCase()}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <div className="text-sm font-medium text-gray-900">{finding.title}</div>
                      {finding.ai_triage?.is_false_positive && (
                        <span className="inline-flex items-center px-2 py-0.5 rounded text-xs bg-gray-100 text-gray-600 mt-1">
                          AI: Likely FP
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4">
                      <div className="text-sm text-gray-900 truncate max-w-xs">{finding.url}</div>
                      {finding.parameter && (
                        <div className="text-sm text-gray-500">param: {finding.parameter}</div>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-500">{finding.module_name}</span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {finding.manual_reviewed ? (
                        <span className="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">
                          {finding.manual_verdict || 'Reviewed'}
                        </span>
                      ) : (
                        <span className="px-2 py-1 text-xs font-semibold rounded-full bg-yellow-100 text-yellow-800">
                          Pending
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <a
                        href={`/findings/${finding.id}`}
                        className="text-primary-600 hover:text-primary-900"
                      >
                        View →
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </main>
    </div>
  );
}

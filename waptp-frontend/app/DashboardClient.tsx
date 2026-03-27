'use client';

import { useState, useEffect } from 'react';
import { 
  ShieldCheckIcon, 
  TargetIcon, 
  ScanIcon, 
  BugIcon
} from './components/icons';

export default function DashboardClient() {
  const [stats, setStats] = useState({
    targets: 0,
    scans: 0,
    findings: 0,
    critical: 0,
    high: 0,
    medium: 0,
    low: 0,
  });
  const [recentScans, setRecentScans] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const targetsRes = await fetch('/api/v1/targets');
      const targets = await targetsRes.json();
      
      const scansRes = await fetch('/api/v1/scans');
      const scans = await scansRes.json();
      
      let totalFindings = 0;
      let critical = 0;
      let high = 0;
      let medium = 0;
      let low = 0;
      
      for (const scan of scans.slice(0, 5)) {
        const findingsRes = await fetch(`/api/v1/scans/${scan.id}/findings`);
        const findings = await findingsRes.json();
        totalFindings += findings.length;
        
        for (const finding of findings) {
          if (finding.severity === 'critical') critical++;
          else if (finding.severity === 'high') high++;
          else if (finding.severity === 'medium') medium++;
          else if (finding.severity === 'low') low++;
        }
      }
      
      setStats({
        targets: targets.length,
        scans: scans.length,
        findings: totalFindings,
        critical,
        high,
        medium,
        low,
      });
      
      setRecentScans(scans.slice(0, 5));
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800';
      case 'running': return 'bg-blue-100 text-blue-800';
      case 'failed': return 'bg-red-100 text-red-800';
      case 'pending': return 'bg-gray-100 text-gray-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <ShieldCheckIcon className="h-8 w-8 text-primary-600" />
              <span className="ml-2 text-xl font-bold text-gray-900">WAPTP</span>
            </div>
            <nav className="flex items-center space-x-4">
              <a href="/" className="text-gray-900 font-medium">Dashboard</a>
              <a href="/targets" className="text-gray-500 hover:text-gray-900">Targets</a>
              <a href="/scans" className="text-gray-500 hover:text-gray-900">Scans</a>
              <a href="/findings" className="text-gray-500 hover:text-gray-900">Findings</a>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatCard 
            title="Total Targets" 
            value={stats.targets} 
            icon={<TargetIcon className="h-6 w-6" />}
            color="blue"
          />
          <StatCard 
            title="Total Scans" 
            value={stats.scans} 
            icon={<ScanIcon className="h-6 w-6" />}
            color="purple"
          />
          <StatCard 
            title="Total Findings" 
            value={stats.findings} 
            icon={<BugIcon className="h-6 w-6" />}
            color="red"
          />
          <StatCard 
            title="Critical/High" 
            value={stats.critical + stats.high} 
            icon={<ShieldCheckIcon className="h-6 w-6" />}
            color="orange"
          />
        </div>

        {/* Severity Breakdown */}
        <div className="bg-white rounded-lg shadow mb-8 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Findings by Severity</h2>
          <div className="grid grid-cols-5 gap-4">
            <SeverityBadge count={stats.critical} label="Critical" color="bg-red-600" />
            <SeverityBadge count={stats.high} label="High" color="bg-orange-500" />
            <SeverityBadge count={stats.medium} label="Medium" color="bg-yellow-500" />
            <SeverityBadge count={stats.low} label="Low" color="bg-green-500" />
            <SeverityBadge count={stats.findings - stats.critical - stats.high - stats.medium - stats.low} label="Info" color="bg-blue-500" />
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow mb-8 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="flex space-x-4">
            <a 
              href="/targets/new"
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
            >
              <TargetIcon className="h-4 w-4 mr-2" />
              Add Target
            </a>
            <a 
              href="/scans/new"
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700"
            >
              <ScanIcon className="h-4 w-4 mr-2" />
              Start Scan
            </a>
          </div>
        </div>

        {/* Recent Scans */}
        <div className="bg-white shadow rounded-lg">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Recent Scans</h2>
          </div>
          <div className="divide-y divide-gray-200">
            {loading ? (
              <div className="px-6 py-4 text-gray-500">Loading...</div>
            ) : recentScans.length === 0 ? (
              <div className="px-6 py-4 text-gray-500">No scans yet. Start your first scan!</div>
            ) : (
              recentScans.map((scan: any) => (
                <div key={scan.id} className="px-6 py-4 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Scan #{scan.id.slice(0, 8)}</p>
                    <p className="text-sm text-gray-500">{scan.scan_type} scan • {scan.modules?.join(', ')}</p>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className={`px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(scan.status)}`}>
                      {scan.status}
                    </span>
                    <a 
                      href={`/scans/${scan.id}`}
                      className="text-primary-600 hover:text-primary-900 text-sm"
                    >
                      View Details →
                    </a>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

function StatCard({ title, value, icon, color }: { title: string; value: number; icon: React.ReactNode; color: string }) {
  const colorClasses: Record<string, string> = {
    blue: 'bg-blue-50 text-blue-600',
    purple: 'bg-purple-50 text-purple-600',
    red: 'bg-red-50 text-red-600',
    orange: 'bg-orange-50 text-orange-600',
  };

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center">
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          {icon}
        </div>
        <div className="ml-4">
          <p className="text-sm font-medium text-gray-500">{title}</p>
          <p className="text-2xl font-semibold text-gray-900">{value}</p>
        </div>
      </div>
    </div>
  );
}

function SeverityBadge({ count, label, color }: { count: number; label: string; color: string }) {
  return (
    <div className="text-center">
      <div className={`${color} text-white rounded-lg p-4 mb-2`}>
        <span className="text-2xl font-bold">{count}</span>
      </div>
      <span className="text-sm font-medium text-gray-600">{label}</span>
    </div>
  );
}

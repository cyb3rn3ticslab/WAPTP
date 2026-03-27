'use client';

import dynamic from 'next/dynamic';

// Dynamically import the dashboard with SSR disabled
const DashboardClient = dynamic(() => import('./DashboardClient'), {
  ssr: false,
  loading: () => (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-gray-500">Loading...</div>
    </div>
  ),
});

export default function Dashboard() {
  return <DashboardClient />;
}

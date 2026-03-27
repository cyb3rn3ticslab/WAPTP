'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { TargetIcon, ChevronLeftIcon } from '../../components/icons';
import AuthConfig from '../../components/AuthConfig';

export default function NewTarget() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [formData, setFormData] = useState({
    url: '',
    name: '',
    description: '',
    scope_include: '',
    scope_exclude: '',
    max_depth: 3,
    rate_limit: 10,
    auth_config: { type: 'none' },
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const payload = {
        ...formData,
        scope_include: formData.scope_include ? formData.scope_include.split('\n').filter(s => s.trim()) : [formData.url],
        scope_exclude: formData.scope_exclude ? formData.scope_exclude.split('\n').filter(s => s.trim()) : [],
      };

      const res = await fetch('/api/v1/targets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Failed to create target');
      }

      router.push('/');
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center h-16">
            <Link href="/" className="text-gray-500 hover:text-gray-700 mr-4">
              <ChevronLeftIcon className="h-6 w-6" />
            </Link>
            <TargetIcon className="h-6 w-6 text-primary-600 mr-2" />
            <h1 className="text-xl font-bold text-gray-900">Add New Target</h1>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {error && (
          <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-md text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="bg-white shadow rounded-lg p-6 space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700">Target URL *</label>
            <input
              type="url"
              required
              value={formData.url}
              onChange={(e) => setFormData({ ...formData, url: e.target.value })}
              placeholder="https://example.com"
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
            />
            <p className="mt-1 text-sm text-gray-500">The base URL of the target application</p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Name</label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              placeholder="My Application"
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Description</label>
            <textarea
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              rows={3}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Max Crawl Depth</label>
              <input
                type="number"
                min={1}
                max={10}
                value={formData.max_depth}
                onChange={(e) => setFormData({ ...formData, max_depth: parseInt(e.target.value) })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Rate Limit (req/s)</label>
              <input
                type="number"
                min={1}
                max={100}
                value={formData.rate_limit}
                onChange={(e) => setFormData({ ...formData, rate_limit: parseInt(e.target.value) })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Scope Include (one per line)</label>
            <textarea
              value={formData.scope_include}
              onChange={(e) => setFormData({ ...formData, scope_include: e.target.value })}
              placeholder="https://example.com&#10;https://api.example.com"
              rows={3}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
            />
            <p className="mt-1 text-sm text-gray-500">Leave empty to use target URL as scope</p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Scope Exclude (one per line)</label>
            <textarea
              value={formData.scope_exclude}
              onChange={(e) => setFormData({ ...formData, scope_exclude: e.target.value })}
              placeholder="https://example.com/logout&#10;https://example.com/admin"
              rows={2}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
            />
          </div>

          <AuthConfig
            authConfig={formData.auth_config}
            onChange={(auth_config) => setFormData({ ...formData, auth_config })}
          />

          <div className="flex justify-end space-x-3">
            <Link
              href="/"
              className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 disabled:opacity-50"
            >
              {loading ? 'Creating...' : 'Create Target'}
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}

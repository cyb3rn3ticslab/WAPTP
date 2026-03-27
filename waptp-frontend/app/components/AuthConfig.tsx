'use client';

import { useState } from 'react';

interface AuthConfigProps {
  authConfig: any;
  onChange: (config: any) => void;
}

export default function AuthConfig({ authConfig, onChange }: AuthConfigProps) {
  const [authType, setAuthType] = useState(authConfig?.type || 'none');

  const handleTypeChange = (type: string) => {
    setAuthType(type);
    onChange({ type });
  };

  const renderAuthFields = () => {
    switch (authType) {
      case 'basic':
        return (
          <div className="space-y-4 mt-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Username</label>
              <input
                type="text"
                onChange={(e) => onChange({ ...authConfig, type: 'basic', username: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Password</label>
              <input
                type="password"
                onChange={(e) => onChange({ ...authConfig, type: 'basic', password: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
          </div>
        );

      case 'bearer':
        return (
          <div className="space-y-4 mt-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Token</label>
              <textarea
                rows={3}
                onChange={(e) => onChange({ ...authConfig, type: 'bearer', token: e.target.value })}
                placeholder="eyJhbGciOiJIUzI1NiIs..."
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
          </div>
        );

      case 'api_key':
        return (
          <div className="space-y-4 mt-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">API Key</label>
              <input
                type="text"
                onChange={(e) => onChange({ ...authConfig, type: 'api_key', key: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Header Name</label>
              <input
                type="text"
                defaultValue="X-API-Key"
                onChange={(e) => onChange({ ...authConfig, type: 'api_key', header_name: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
          </div>
        );

      case 'cookie':
        return (
          <div className="space-y-4 mt-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Cookies (JSON format)</label>
              <textarea
                rows={4}
                onChange={(e) => {
                  try {
                    const cookies = JSON.parse(e.target.value);
                    onChange({ ...authConfig, type: 'cookie', cookies });
                  } catch {
                    onChange({ ...authConfig, type: 'cookie', cookies: e.target.value });
                  }
                }}
                placeholder='{"session": "abc123", "auth": "xyz789"}'
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
              <p className="mt-1 text-sm text-gray-500">Enter cookies as JSON object</p>
            </div>
          </div>
        );

      case 'form':
        return (
          <div className="space-y-4 mt-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Login URL</label>
              <input
                type="url"
                onChange={(e) => onChange({ ...authConfig, type: 'form', login_url: e.target.value })}
                placeholder="https://example.com/login"
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Username</label>
              <input
                type="text"
                onChange={(e) => onChange({ ...authConfig, type: 'form', username: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Password</label>
              <input
                type="password"
                onChange={(e) => onChange({ ...authConfig, type: 'form', password: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Username Field Name</label>
              <input
                type="text"
                defaultValue="username"
                onChange={(e) => onChange({ ...authConfig, type: 'form', username_field: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Password Field Name</label>
              <input
                type="text"
                defaultValue="password"
                onChange={(e) => onChange({ ...authConfig, type: 'form', password_field: e.target.value })}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Success Indicator (optional)</label>
              <input
                type="text"
                onChange={(e) => onChange({ ...authConfig, type: 'form', success_indicator: e.target.value })}
                placeholder="URL path or CSS selector"
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
              />
              <p className="mt-1 text-sm text-gray-500">URL path (e.g., /dashboard) or element selector indicating successful login</p>
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="border rounded-md p-4">
      <label className="block text-sm font-medium text-gray-700 mb-2">Authentication</label>
      <select
        value={authType}
        onChange={(e) => handleTypeChange(e.target.value)}
        className="block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
      >
        <option value="none">No Authentication</option>
        <option value="basic">HTTP Basic Auth</option>
        <option value="bearer">Bearer Token</option>
        <option value="api_key">API Key</option>
        <option value="cookie">Cookie</option>
        <option value="form">Form-based Login</option>
      </select>
      {renderAuthFields()}
    </div>
  );
}

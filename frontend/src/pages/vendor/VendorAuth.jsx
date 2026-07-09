import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../../lib/store';
import AuthPage from '../customer/AuthPage';

export default function VendorAuth() {
  const { user, loaded } = useAuth();
  if (loaded && user) return <Navigate to="/vendor" replace />;
  return (
    <div className="portal-vendor min-h-screen bg-background px-4">
      <AuthPage portal="vendor" />
    </div>
  );
}

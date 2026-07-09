import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../../lib/store';
import AuthPage from '../customer/AuthPage';

export default function AdminLogin() {
  const { user, loaded } = useAuth();
  if (loaded && user) return <Navigate to="/admin" replace />;
  return (
    <div className="portal-admin min-h-screen bg-background px-4">
      <AuthPage portal="admin" />
    </div>
  );
}

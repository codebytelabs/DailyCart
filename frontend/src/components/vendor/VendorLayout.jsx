import React from 'react';
import { Link, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Package, CalendarClock, Boxes, Wrench, Clock3, Wallet, UserCog, LogOut, Store, Hourglass, ShieldX } from 'lucide-react';
import { Button } from '../ui/button';
import { Card } from '../ui/card';
import { useAuth } from '../../lib/store';
import { cn } from '../../lib/utils';

function KycGate({ vendor }) {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const rejected = vendor.kyc_status === 'rejected';
  return (
    <div className="flex min-h-[70vh] items-center justify-center px-4">
      <Card data-testid="vendor-kyc-pending" className="max-w-md rounded-2xl p-6 text-center">
        <div className="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-muted">
          {rejected ? <ShieldX className="h-7 w-7 text-destructive" /> : <Hourglass className="h-7 w-7 text-amber-500" />}
        </div>
        <h1 className="font-display text-xl font-bold">{rejected ? 'KYC rejected' : 'KYC under review'}</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          {rejected
            ? `Your verification for “${vendor.name}” was rejected${vendor.kyc?.decision_note ? `: ${vendor.kyc.decision_note}` : '.'} Please contact support.`
            : `Thanks for registering “${vendor.name}”. Our team is verifying your details — you’ll go live once approved (usually within 24 hours).`}
        </p>
        <div className="mt-5 flex justify-center gap-2">
          <Button type="button" variant="outline" onClick={() => navigate('/')}>Browse as customer</Button>
          <Button type="button" variant="ghost" className="gap-1.5 text-destructive" onClick={() => { logout(); navigate('/vendor/auth'); }}>
            <LogOut className="h-4 w-4" aria-hidden /> Logout
          </Button>
        </div>
      </Card>
    </div>
  );
}

export default function VendorLayout() {
  const { user, vendor, loaded, logout } = useAuth();
  const { pathname } = useLocation();
  const navigate = useNavigate();

  if (!loaded) return null;
  if (!user) return <Navigate to="/vendor/auth" replace />;
  if (!vendor) return <Navigate to="/vendor/onboarding" replace />;
  if (vendor.kyc_status !== 'approved') return <div className="portal-vendor min-h-screen bg-background"><KycGate vendor={vendor} /></div>;

  const isMart = vendor.type === 'mart';
  const nav = [
    { to: '/vendor', icon: LayoutDashboard, label: 'Dashboard', end: true },
    ...(isMart
      ? [{ to: '/vendor/orders', icon: Package, label: 'Orders' }, { to: '/vendor/inventory', icon: Boxes, label: 'Inventory' }]
      : [{ to: '/vendor/jobs', icon: CalendarClock, label: 'Jobs' }, { to: '/vendor/services', icon: Wrench, label: 'Services' }, { to: '/vendor/availability', icon: Clock3, label: 'Availability' }]),
    { to: '/vendor/earnings', icon: Wallet, label: 'Earnings' },
    { to: '/vendor/profile', icon: UserCog, label: 'Profile' },
  ];

  return (
    <div className="portal-vendor min-h-screen bg-background">
      <header className="sticky top-0 z-40 border-b bg-background/95 backdrop-blur">
        <div className="flex items-center gap-3 px-4 py-3">
          <Link to="/vendor" className="flex items-center gap-1.5 font-display text-lg font-bold tracking-tight">
            <Store className="h-5 w-5 text-[hsl(var(--primary))]" aria-hidden />
            Daily<span className="text-[hsl(var(--primary))]">Pro</span>
          </Link>
          <span className="hidden max-w-[200px] truncate rounded-full bg-muted px-3 py-1 text-xs font-medium text-muted-foreground sm:inline-block" title={vendor.name}>{vendor.name}</span>
          <div className="ml-auto flex items-center gap-2">
            <Button type="button" variant="ghost" size="sm" onClick={() => navigate('/')}>Customer app</Button>
            <Button type="button" data-testid="vendor-logout-button" variant="outline" size="sm" className="gap-1.5" onClick={() => { logout(); navigate('/vendor/auth'); }}>
              <LogOut className="h-4 w-4" aria-hidden /> Logout
            </Button>
          </div>
        </div>
      </header>

      <div className="flex">
        <aside className="sticky top-[57px] hidden h-[calc(100vh-57px)] w-48 shrink-0 border-r bg-card md:block">
          <nav aria-label="Vendor" className="space-y-0.5 p-2">
            {nav.map(({ to, icon: Icon, label, end }) => {
              const active = end ? pathname === to : pathname.startsWith(to);
              return (
                <Link key={to} to={to} data-testid={`vendor-nav-${label.toLowerCase()}`} aria-current={active ? 'page' : undefined}
                  className={cn('flex items-center gap-2 rounded-lg px-2.5 py-1.5 text-sm font-medium transition-colors',
                    active ? 'bg-[hsl(var(--accent))] text-[hsl(var(--accent-foreground))]' : 'text-muted-foreground hover:bg-muted')}>
                  <Icon className="h-4 w-4 shrink-0" aria-hidden /> {label}
                </Link>
              );
            })}
          </nav>
        </aside>

        <main className="min-w-0 flex-1 p-4 md:p-6">
          <nav aria-label="Vendor sections" className="mb-4 flex gap-2 overflow-x-auto no-scrollbar md:hidden">
            {nav.map(({ to, label, end }) => {
              const active = end ? pathname === to : pathname.startsWith(to);
              return (
                <Link key={to} to={to} aria-current={active ? 'page' : undefined}
                  className={cn('shrink-0 rounded-lg border px-3 py-1.5 text-sm font-medium', active ? 'border-transparent bg-[hsl(var(--primary))] text-white' : 'bg-card')}>
                  {label}
                </Link>
              );
            })}
          </nav>
          <Outlet />
        </main>
      </div>
    </div>
  );
}

import React, { useCallback, useEffect, useState } from 'react';
import { Card } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
import { api, errMsg } from '../../lib/api';
import { toast } from 'sonner';
import { EmptyState, RowSkeletons, StatusBadge, RatingPill } from '../../components/shared/bits';
import { Store } from 'lucide-react';

export default function VendorsAdmin() {
  const [vendors, setVendors] = useState(null);
  const [busyId, setBusyId] = useState(null);

  const load = useCallback(() => {
    api.get('/admin/vendors').then(({ data }) => setVendors(data)).catch(() => setVendors([]));
  }, []);

  useEffect(() => { load(); }, [load]);

  const toggle = async (v) => {
    setBusyId(v.id);
    try {
      await api.patch(`/admin/vendors/${v.id}/active`, { is_active: !v.is_active });
      toast.success(v.is_active ? `${v.name} deactivated` : `${v.name} activated`);
      load();
    } catch (e) { toast.error(errMsg(e)); } finally { setBusyId(null); }
  };

  return (
    <div className="space-y-4">
      <h1 className="font-display text-xl font-bold">Vendors</h1>
      {!vendors ? <RowSkeletons /> : vendors.length === 0 ? (
        <EmptyState icon={Store} title="No vendors registered" />
      ) : (
        <Card className="overflow-x-auto rounded-xl">
          <Table data-testid="admin-vendors-table">
            <TableHeader>
              <TableRow>
                <TableHead>Vendor</TableHead>
                <TableHead>Type</TableHead>
                <TableHead>City</TableHead>
                <TableHead>Rating</TableHead>
                <TableHead>KYC</TableHead>
                <TableHead>Active</TableHead>
                <TableHead className="text-right">Action</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {vendors.map((v) => (
                <TableRow key={v.id} data-testid="admin-vendor-row">
                  <TableCell className="font-medium">{v.name}</TableCell>
                  <TableCell className="capitalize">{v.type}</TableCell>
                  <TableCell>{v.city}</TableCell>
                  <TableCell><RatingPill rating={v.rating} count={v.review_count} /></TableCell>
                  <TableCell><StatusBadge status={v.kyc_status} /></TableCell>
                  <TableCell>
                    <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${v.is_active ? 'bg-[hsl(var(--serve-soft))] text-[hsl(var(--serve-soft-foreground))]' : 'bg-red-100 text-red-700'}`}>
                      {v.is_active ? 'Active' : 'Deactivated'}
                    </span>
                  </TableCell>
                  <TableCell className="text-right">
                    <Button data-testid="admin-vendor-toggle-button" size="sm" variant={v.is_active ? 'outline' : 'default'}
                      className={v.is_active ? 'text-destructive' : ''} disabled={busyId === v.id} onClick={() => toggle(v)}>
                      {v.is_active ? 'Deactivate' : 'Activate'}
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </Card>
      )}
    </div>
  );
}

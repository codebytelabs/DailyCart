import React, { useEffect, useState } from 'react';
import { Card } from '../../components/ui/card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../../components/ui/table';
import { api } from '../../lib/api';
import { EmptyState, RowSkeletons } from '../../components/shared/bits';
import { Users } from 'lucide-react';

export default function UsersAdmin() {
  const [users, setUsers] = useState(null);

  useEffect(() => {
    api.get('/admin/users').then(({ data }) => setUsers(data)).catch(() => setUsers([]));
  }, []);

  return (
    <div className="space-y-4">
      <h1 className="font-display text-xl font-bold">Users</h1>
      {!users ? <RowSkeletons /> : users.length === 0 ? (
        <EmptyState icon={Users} title="No users" />
      ) : (
        <Card className="overflow-x-auto rounded-xl">
          <Table data-testid="admin-users-table">
            <TableHeader>
              <TableRow>
                <TableHead>Name</TableHead>
                <TableHead>Email</TableHead>
                <TableHead>Phone</TableHead>
                <TableHead>Roles</TableHead>
                <TableHead>Joined</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {users.map((u) => (
                <TableRow key={u.id} data-testid="admin-user-row">
                  <TableCell className="font-medium">{u.name}</TableCell>
                  <TableCell>{u.email || '—'}</TableCell>
                  <TableCell>{u.phone || '—'}</TableCell>
                  <TableCell>
                    <div className="flex flex-wrap gap-1">
                      {(u.capabilities || []).map((c) => (
                        <span key={c} className="rounded-full bg-muted px-2 py-0.5 text-xs capitalize">{c.replace('_', ' ')}</span>
                      ))}
                    </div>
                  </TableCell>
                  <TableCell className="text-xs text-muted-foreground">{new Date(u.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </Card>
      )}
    </div>
  );
}

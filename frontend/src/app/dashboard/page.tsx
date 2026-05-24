'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, Clock, Database, Layers, Play, RefreshCw } from 'lucide-react';
import { useState } from 'react';
import { getProducts, getDigest, triggerTask } from '@/lib/api';
import StatCard from '@/components/dashboard/StatCard';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';

function formatDate(iso: string) {
  return new Date(iso).toLocaleString(undefined, {
    month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit',
  });
}

export default function DashboardOverview() {
  const qc = useQueryClient();
  const [toast, setToast] = useState<string | null>(null);

  const productsQ = useQuery({
    queryKey: ['products', 'total'],
    queryFn: () => getProducts(0, 1),
    refetchInterval: 30_000,
  });

  const digestQ = useQuery({
    queryKey: ['digest', 20],
    queryFn: () => getDigest(20),
    refetchInterval: 30_000,
  });

  const triggerMut = useMutation({
    mutationFn: (taskName: string) => triggerTask(taskName),
    onSuccess: (data) => {
      setToast(`Task queued — ID: ${data.task_id}`);
      setTimeout(() => setToast(null), 5000);
      qc.invalidateQueries({ queryKey: ['digest'] });
    },
  });

  const digest = digestQ.data ?? [];
  const highRisk = digest.filter((r) => {
    const res = r.result as Record<string, unknown> | null;
    return res && (res.risk_level === 'HIGH' || res.highest_risk === 'HIGH');
  }).length;

  const lastScan = digest.find((r) => r.report_type === 'nightly_scan');

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-2xl font-semibold">Overview</h1>
        <p className="text-muted-foreground text-sm mt-1">Platform health and recent activity</p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard
          label="Total Products"
          value={productsQ.data?.total}
          icon={Database}
          loading={productsQ.isLoading}
        />
        <StatCard
          label="High Risk Detections"
          value={highRisk}
          icon={AlertTriangle}
          loading={digestQ.isLoading}
          accent={highRisk > 0 ? 'danger' : 'success'}
        />
        <StatCard
          label="Last Scan"
          value={lastScan ? formatDate(lastScan.created_at) : 'Never'}
          icon={Clock}
          loading={digestQ.isLoading}
        />
        <StatCard
          label="Reports (30 days)"
          value={digest.length}
          icon={Layers}
          loading={digestQ.isLoading}
        />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Recent reports */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Recent Reports</CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              {digestQ.isLoading ? (
                <div className="px-6 py-8 flex justify-center">
                  <RefreshCw className="w-5 h-5 animate-spin text-muted-foreground" />
                </div>
              ) : digest.length === 0 ? (
                <p className="px-6 py-6 text-sm text-muted-foreground">No reports yet.</p>
              ) : (
                <div className="divide-y divide-border">
                  {digest.slice(0, 10).map((r) => (
                    <div key={r.id} className="flex items-center gap-4 px-6 py-3">
                      <Badge variant={r.success ? 'success' : 'danger'} className="shrink-0">
                        {r.success ? 'ok' : 'fail'}
                      </Badge>
                      <span className="text-sm font-medium truncate flex-1">{r.report_type}</span>
                      <span className="text-xs text-muted-foreground shrink-0">
                        {formatDate(r.created_at)}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Quick actions */}
        <div>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button
                variant="outline"
                className="w-full justify-start gap-2"
                onClick={() => triggerMut.mutate('rebuild_product_index')}
                disabled={triggerMut.isPending}
              >
                <RefreshCw className={`w-4 h-4 ${triggerMut.isPending ? 'animate-spin' : ''}`} />
                Rebuild Index
              </Button>
              <Button
                variant="outline"
                className="w-full justify-start gap-2"
                onClick={() => triggerMut.mutate('nightly_duplicate_scan')}
                disabled={triggerMut.isPending}
              >
                <Play className="w-4 h-4" />
                Run Nightly Scan
              </Button>
              {toast && (
                <div className="rounded-lg bg-primary/10 border border-primary/20 px-3 py-2 text-xs text-primary break-all">
                  {toast}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

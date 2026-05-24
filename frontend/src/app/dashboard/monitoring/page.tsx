'use client';

import { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { CheckCircle2, Play, RefreshCw, XCircle } from 'lucide-react';
import { getSchedule, getDigest, triggerTask, type DigestReport } from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';

const FILTER_TYPES = ['All', 'nightly_scan', 'digest', 'weekly_sweep'] as const;
type FilterType = (typeof FILTER_TYPES)[number];

function formatDate(iso: string) {
  return new Date(iso).toLocaleString(undefined, {
    month: 'short', day: 'numeric', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

function ResultPreview({ result }: { result: Record<string, unknown> }) {
  const [open, setOpen] = useState(false);
  const preview = JSON.stringify(result).slice(0, 120);
  return (
    <div>
      <button
        type="button"
        className="text-xs text-muted-foreground hover:text-foreground transition-colors text-left"
        onClick={() => setOpen(!open)}
      >
        {open ? 'Hide JSON ▲' : `${preview}… ▼`}
      </button>
      {open && (
        <pre className="mt-2 text-xs bg-secondary/60 rounded p-3 overflow-x-auto whitespace-pre-wrap break-all">
          {JSON.stringify(result, null, 2)}
        </pre>
      )}
    </div>
  );
}

export default function MonitoringPage() {
  const [filter, setFilter] = useState<FilterType>('All');
  const [toast, setToast] = useState<string | null>(null);

  const scheduleQ = useQuery({
    queryKey: ['schedule'],
    queryFn: getSchedule,
  });

  const digestQ = useQuery({
    queryKey: ['digest', 'all'],
    queryFn: () => getDigest(50),
    refetchInterval: 60_000,
  });

  const triggerMut = useMutation({
    mutationFn: (name: string) => triggerTask(name),
    onSuccess: (data) => {
      setToast(`Queued "${data.task_name}" — task ID: ${data.task_id}`);
      setTimeout(() => setToast(null), 6000);
    },
    onError: (e: Error) => {
      setToast(`Error: ${e.message}`);
      setTimeout(() => setToast(null), 5000);
    },
  });

  const reports: DigestReport[] = digestQ.data ?? [];
  const filtered = filter === 'All' ? reports : reports.filter((r) => r.report_type === filter);

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-2xl font-semibold">Monitoring</h1>
        <p className="text-muted-foreground text-sm mt-1">Scheduled jobs and automated scan results</p>
      </div>

      {toast && (
        <div className="mb-6 rounded-lg bg-primary/10 border border-primary/20 px-4 py-3 text-sm text-primary break-all">
          {toast}
        </div>
      )}

      {/* Scheduled Jobs */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="text-base">Scheduled Jobs</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          {scheduleQ.isLoading ? (
            <div className="px-6 py-8 flex justify-center">
              <RefreshCw className="w-5 h-5 animate-spin text-muted-foreground" />
            </div>
          ) : !scheduleQ.data?.length ? (
            <p className="px-6 py-6 text-sm text-muted-foreground">No scheduled jobs configured.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left px-6 py-3 font-medium text-muted-foreground">Task</th>
                    <th className="text-left px-6 py-3 font-medium text-muted-foreground">Schedule</th>
                    <th className="text-left px-6 py-3 font-medium text-muted-foreground">Description</th>
                    <th className="px-6 py-3" />
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {scheduleQ.data.map((job) => (
                    <tr key={job.task} className="hover:bg-secondary/30 transition-colors">
                      <td className="px-6 py-3 font-medium">{job.task}</td>
                      <td className="px-6 py-3">
                        <code className="text-xs bg-secondary px-1.5 py-0.5 rounded">{job.cron}</code>
                      </td>
                      <td className="px-6 py-3 text-muted-foreground">{job.description}</td>
                      <td className="px-6 py-3 text-right">
                        <Button
                          variant="outline"
                          size="sm"
                          className="gap-1.5"
                          onClick={() => triggerMut.mutate(job.task)}
                          disabled={triggerMut.isPending}
                        >
                          <Play className="w-3.5 h-3.5" />
                          Trigger
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Digest Reports */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-base font-semibold">Digest Reports</h2>
          <div className="flex gap-1.5">
            {FILTER_TYPES.map((t) => (
              <button
                key={t}
                type="button"
                onClick={() => setFilter(t)}
                className={`px-3 py-1 rounded-md text-xs font-medium transition-colors ${
                  filter === t
                    ? 'bg-primary text-primary-foreground'
                    : 'bg-secondary text-muted-foreground hover:text-foreground'
                }`}
              >
                {t}
              </button>
            ))}
          </div>
        </div>

        {digestQ.isLoading ? (
          <div className="py-12 flex justify-center">
            <RefreshCw className="w-5 h-5 animate-spin text-muted-foreground" />
          </div>
        ) : filtered.length === 0 ? (
          <Card>
            <CardContent className="py-12 text-center text-sm text-muted-foreground">
              No reports{filter !== 'All' ? ` of type "${filter}"` : ''} yet.
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-3">
            {filtered.map((r) => (
              <Card key={r.id}>
                <CardContent className="p-5">
                  <div className="flex items-start gap-4">
                    <div className="mt-0.5 shrink-0">
                      {r.success ? (
                        <CheckCircle2 className="w-5 h-5 text-emerald-500" />
                      ) : (
                        <XCircle className="w-5 h-5 text-destructive" />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-3 mb-1">
                        <Badge variant={r.success ? 'success' : 'danger'}>
                          {r.report_type}
                        </Badge>
                        <span className="text-xs text-muted-foreground">{formatDate(r.created_at)}</span>
                      </div>
                      <ResultPreview result={r.result ?? {}} />
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

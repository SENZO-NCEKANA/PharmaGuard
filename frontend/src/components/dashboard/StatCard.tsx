import { LucideIcon } from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface StatCardProps {
  label: string;
  value: string | number | undefined;
  icon: LucideIcon;
  loading?: boolean;
  accent?: 'default' | 'danger' | 'success' | 'warning';
}

const accentClasses = {
  default: 'bg-primary/10 text-primary',
  danger: 'bg-destructive/10 text-destructive',
  success: 'bg-emerald-500/10 text-emerald-500',
  warning: 'bg-amber-500/10 text-amber-500',
};

export default function StatCard({ label, value, icon: Icon, loading, accent = 'default' }: StatCardProps) {
  return (
    <Card>
      <CardContent className="p-5 flex items-center gap-4">
        <div className={cn('w-11 h-11 rounded-lg flex items-center justify-center shrink-0', accentClasses[accent])}>
          <Icon className="w-5 h-5" />
        </div>
        <div className="min-w-0">
          <p className="text-sm text-muted-foreground truncate">{label}</p>
          {loading ? (
            <div className="h-7 w-20 rounded bg-secondary animate-pulse mt-1" />
          ) : (
            <p className="text-2xl font-semibold tracking-tight truncate">{value ?? '—'}</p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

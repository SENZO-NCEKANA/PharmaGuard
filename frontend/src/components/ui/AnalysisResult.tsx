'use client';

import { AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
interface AnalysisResultProps {
  loading: boolean;
  error: string | null;
  children?: React.ReactNode;
}

export default function AnalysisResult({ loading, error, children }: AnalysisResultProps) {
  if (loading) {
    return (
      <Card className="mt-8">
        <CardContent className="py-12 flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-8 h-8 text-primary animate-spin" />
          <p className="text-muted-foreground text-sm">Running analysis…</p>
          <div className="w-full max-w-xs h-2 rounded-full bg-secondary overflow-hidden">
            <div className="h-full w-1/3 bg-primary rounded-full animate-pulse" />
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="mt-8 border-destructive/30 bg-destructive/5">
        <CardHeader className="pb-2">
          <CardTitle className="text-base flex items-center gap-2 text-destructive">
            <AlertCircle className="w-5 h-5 shrink-0" />
            Analysis failed
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">{error}</p>
        </CardContent>
      </Card>
    );
  }

  if (!children) return null;

  return (
    <Card className="mt-8 border-primary/20">
      <CardHeader className="pb-2">
        <CardTitle className="text-base flex items-center gap-2">
          <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0" />
          Results
        </CardTitle>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}

function riskVariant(level: string): 'success' | 'warning' | 'danger' | 'default' {
  const n = level.toLowerCase();
  if (n === 'high') return 'danger';
  if (n === 'medium') return 'warning';
  if (n === 'low') return 'success';
  return 'default';
}

export function RiskBadge({ level }: { level: string }) {
  return (
    <Badge variant={riskVariant(level)} className="capitalize">
      {level} risk
    </Badge>
  );
}

export function ResultList({ title, items }: { title: string; items: string[] }) {
  if (!items.length) return null;
  return (
    <div className="mb-4 last:mb-0">
      <h4 className="text-sm font-semibold text-foreground mb-2">{title}</h4>
      <ul className="list-disc list-inside space-y-1 text-sm text-muted-foreground">
        {items.map((item, i) => (
          <li key={i}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

export function ResultText({ label, text }: { label: string; text: string }) {
  return (
    <div className="mb-4 last:mb-0">
      <h4 className="text-sm font-semibold text-foreground mb-2">{label}</h4>
      <p className="text-sm text-muted-foreground whitespace-pre-wrap leading-relaxed">{text}</p>
    </div>
  );
}

export function ConfidenceBar({ value }: { value: number }) {
  const pct = Math.round(Math.min(100, Math.max(0, value * (value <= 1 ? 100 : 1))));
  return (
    <div className="mb-4 last:mb-0">
      <div className="flex justify-between text-sm mb-2">
        <span className="font-medium text-foreground">Confidence</span>
        <span className="text-muted-foreground">{pct}%</span>
      </div>
      <div className="h-2 bg-secondary rounded-full overflow-hidden">
        <div
          className="h-full rounded-full bg-gradient-to-r from-primary to-accent transition-all duration-500"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

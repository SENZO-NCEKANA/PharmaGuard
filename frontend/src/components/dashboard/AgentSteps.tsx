'use client';

import { useState } from 'react';
import { ChevronDown, ChevronRight, Wrench } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { AgentStep } from '@/lib/api';

interface AgentStepsProps {
  steps: AgentStep[];
  orchestrationSteps?: string[];
}

function StepRow({ step, index }: { step: AgentStep; index: number }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="border border-border rounded-lg overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className="w-full flex items-center gap-3 px-4 py-3 text-left hover:bg-secondary/50 transition-colors"
      >
        <span className="w-6 h-6 rounded-full bg-primary/10 text-primary text-xs font-semibold flex items-center justify-center shrink-0">
          {index + 1}
        </span>
        <Wrench className="w-3.5 h-3.5 text-muted-foreground shrink-0" />
        <span className="flex-1 text-sm font-medium truncate">{step.tool}</span>
        {open ? (
          <ChevronDown className="w-4 h-4 text-muted-foreground shrink-0" />
        ) : (
          <ChevronRight className="w-4 h-4 text-muted-foreground shrink-0" />
        )}
      </button>
      {open && (
        <div className="px-4 pb-4 border-t border-border bg-muted/30 space-y-3 text-xs">
          <div className="pt-3">
            <p className="font-semibold text-muted-foreground mb-1">Input</p>
            <pre className="whitespace-pre-wrap break-all text-foreground/80">
              {JSON.stringify(step.input, null, 2)}
            </pre>
          </div>
          <div>
            <p className="font-semibold text-muted-foreground mb-1">Output</p>
            <p className="whitespace-pre-wrap break-all text-foreground/80">{step.output}</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default function AgentSteps({ steps, orchestrationSteps }: AgentStepsProps) {
  const [collapsed, setCollapsed] = useState(false);
  if (!steps.length && !orchestrationSteps?.length) return null;

  return (
    <div className="mt-6">
      <button
        type="button"
        onClick={() => setCollapsed(!collapsed)}
        className="flex items-center gap-2 text-sm font-semibold text-muted-foreground hover:text-foreground mb-3 transition-colors"
      >
        {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        Agent Steps ({steps.length})
      </button>

      {!collapsed && (
        <div className="space-y-2">
          {orchestrationSteps && orchestrationSteps.length > 0 && (
            <div className="px-4 py-3 rounded-lg bg-secondary/60 text-xs text-muted-foreground space-y-1 mb-3">
              <p className="font-semibold text-foreground mb-1">Orchestration pipeline</p>
              {orchestrationSteps.map((s, i) => (
                <p key={i}>{s}</p>
              ))}
            </div>
          )}
          {steps.map((step, i) => (
            <StepRow key={i} step={step} index={i} />
          ))}
        </div>
      )}
    </div>
  );
}

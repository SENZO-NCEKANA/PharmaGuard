import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { cn } from '@/lib/utils';

interface FormFieldProps {
  label: string;
  error?: string;
  children?: React.ReactNode;
  hint?: string;
}

export function FormField({ label, error, children, hint }: FormFieldProps) {
  return (
    <div className="mb-4">
      <label className="block text-sm font-medium text-foreground mb-1.5">{label}</label>
      {children}
      {hint && <p className="mt-1.5 text-xs text-muted-foreground">{hint}</p>}
      {error && <p className="mt-1.5 text-sm text-destructive">{error}</p>}
    </div>
  );
}

export { Input, Textarea };

export const inputClassName = cn(
  'flex h-10 w-full rounded-lg border border-input bg-background px-3 py-2 text-sm'
);

export const textareaClassName = cn(
  'flex min-h-[88px] w-full rounded-lg border border-input bg-background px-3 py-2 text-sm resize-y'
);

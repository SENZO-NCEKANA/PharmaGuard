import PageShell from './PageShell';
import { cn } from '@/lib/utils';

interface ContentPageProps {
  title: string;
  subtitle: string;
  lastUpdated?: string;
  children: React.ReactNode;
  className?: string;
}

export default function ContentPage({
  title,
  subtitle,
  lastUpdated,
  children,
  className,
}: ContentPageProps) {
  return (
    <PageShell>
      <div className={cn('pt-24 pb-16 px-4 sm:px-6 lg:px-8', className)}>
        <header className="max-w-3xl mx-auto mb-12">
          <h1 className="text-3xl md:text-4xl font-display font-bold mb-4">{title}</h1>
          <p className="text-lg text-muted-foreground leading-relaxed">{subtitle}</p>
          {lastUpdated && (
            <p className="text-sm text-muted-foreground mt-4">Last updated: {lastUpdated}</p>
          )}
        </header>
        <div className="max-w-3xl mx-auto">{children}</div>
      </div>
    </PageShell>
  );
}

import AgentWidget from '@/components/agent/AgentWidget';
import SiteFooter from './SiteFooter';
import SiteNav from './SiteNav';

interface PageShellProps {
  children: React.ReactNode;
  showGrid?: boolean;
}

export default function PageShell({ children, showGrid = false }: PageShellProps) {
  return (
    <div className="min-h-screen bg-background flex flex-col">
      <SiteNav />
      <main className={showGrid ? 'flex-1 dot-grid hero-glow' : 'flex-1'}>{children}</main>
      <SiteFooter />
      <AgentWidget />
    </div>
  );
}

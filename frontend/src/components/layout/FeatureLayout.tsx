import Link from 'next/link';
import { ChevronRight, type LucideIcon } from 'lucide-react';
import PageShell from './PageShell';
interface FeatureLayoutProps {
  title: string;
  description: string;
  icon: LucideIcon;
  children: React.ReactNode;
}

export default function FeatureLayout({
  title,
  description,
  icon: Icon,
  children,
}: FeatureLayoutProps) {
  return (
    <PageShell>
      <div className="pt-24 pb-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          <nav className="flex items-center gap-1 text-sm text-muted-foreground mb-8">
            <Link href="/" className="hover:text-foreground transition-colors">
              Home
            </Link>
            <ChevronRight className="w-4 h-4" />
            <Link href="/features" className="hover:text-foreground transition-colors">
              Features
            </Link>
            <ChevronRight className="w-4 h-4" />
            <span className="text-foreground">{title}</span>
          </nav>

          <div className="flex items-start gap-4 mb-8">
            <div className="w-12 h-12 rounded-xl bg-primary/10 border border-primary/30 flex items-center justify-center shrink-0">
              <Icon className="w-6 h-6 text-primary" />
            </div>
            <div>
              <h1 className="text-3xl md:text-4xl font-display font-bold mb-2">{title}</h1>
              <p className="text-muted-foreground text-lg leading-relaxed">{description}</p>
            </div>
          </div>

          {children}
        </div>
      </div>
    </PageShell>
  );
}

import Link from 'next/link';
import { ArrowRight, BarChart3, Eye, FileSearch, Package } from 'lucide-react';
import PageShell from '@/components/layout/PageShell';
import { Card, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

const tools = [
  {
    href: '/features/name',
    title: 'Name Analysis',
    description: 'Detect phonetic and semantic similarity between proposed and existing product names.',
    icon: FileSearch,
  },
  {
    href: '/features/packaging',
    title: 'Packaging Analysis',
    description: 'Upload packaging images for OCR extraction and side-by-side comparison.',
    icon: Package,
  },
  {
    href: '/features/risk',
    title: 'Risk Assessment',
    description: 'Classify products and assess regulatory risk with confidence scores.',
    icon: BarChart3,
  },
  {
    href: '/features/surveillance',
    title: 'Surveillance',
    description: 'Monitor products against your registry for naming conflicts and risks.',
    icon: Eye,
  },
];

export default function FeaturesHubPage() {
  return (
    <PageShell>
      <div className="pt-24 pb-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-5xl mx-auto">
          <div className="mb-12">
            <h1 className="text-3xl md:text-4xl font-display font-bold mb-3">Analysis tools</h1>
            <p className="text-muted-foreground text-lg">
              Choose a tool to start pharmaceutical similarity analysis.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {tools.map(({ href, title, description, icon: Icon }) => (
              <Link key={href} href={href} className="group">
                <Card className="h-full transition-all hover:border-primary/40 hover:shadow-glow-sm">
                  <CardHeader>
                    <div className="w-10 h-10 rounded-lg bg-primary/10 border border-primary/20 flex items-center justify-center mb-2 group-hover:border-primary/40 transition-colors">
                      <Icon className="w-5 h-5 text-primary" />
                    </div>
                    <CardTitle className="text-xl">{title}</CardTitle>
                    <CardDescription className="leading-relaxed">{description}</CardDescription>
                  </CardHeader>
                  <div className="px-6 pb-6">
                    <span className="inline-flex items-center text-sm font-medium text-primary">
                      Open tool
                      <ArrowRight className="w-4 h-4 ml-1 group-hover:translate-x-0.5 transition-transform" />
                    </span>
                  </div>
                </Card>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </PageShell>
  );
}

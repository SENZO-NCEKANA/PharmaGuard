import Link from 'next/link';
import {
  ArrowRight,
  BarChart3,
  Eye,
  FileSearch,
  Package,
  Play,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Users,
} from 'lucide-react';
import PageShell from '@/components/layout/PageShell';
import { buttonVariants } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

const stats = [
  { value: '99.8%', label: 'Accuracy Rate' },
  { value: '50K+', label: 'Products Analyzed' },
  { value: '<2s', label: 'Analysis Time' },
  { value: '24/7', label: 'Monitoring' },
];

const features = [
  {
    href: '/features/name',
    title: 'Name Analysis',
    description: 'Phonetic and semantic analysis to detect similar pharmaceutical names.',
    icon: FileSearch,
  },
  {
    href: '/features/packaging',
    title: 'Packaging Analysis',
    description: 'OCR and visual comparison of packaging labels and design elements.',
    icon: Package,
  },
  {
    href: '/features/risk',
    title: 'Risk Assessment',
    description: 'Explainable AI risk scores for regulatory compliance decisions.',
    icon: BarChart3,
  },
  {
    href: '/features/surveillance',
    title: 'Surveillance',
    description: 'Post-market monitoring and real-time counterfeit detection.',
    icon: Eye,
  },
];

const techStack = ['PaddleOCR', 'PyTorch', 'Transformers', 'FAISS', 'FastAPI', 'Next.js'];

export default function Home() {
  return (
    <PageShell showGrid>
      {/* Hero */}
      <section className="relative pt-32 pb-24 px-4 sm:px-6 lg:px-8 overflow-hidden">
        <div className="max-w-7xl mx-auto text-center fade-in">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full border border-border bg-card/80 text-sm text-muted-foreground mb-8">
            <Sparkles className="w-4 h-4 text-primary" />
            AI-Powered Pharmaceutical Safety
          </div>
          <h1 className="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-display font-bold mb-6 leading-[1.1] max-w-4xl mx-auto">
            Pharmaceutical similarity{' '}
            <span className="text-gradient">detection platform</span>
          </h1>
          <p className="text-lg md:text-xl text-muted-foreground mb-10 max-w-2xl mx-auto leading-relaxed">
            Advanced analysis for South African regulatory compliance, counterfeit detection, and post-market
            surveillance — built for regulatory teams.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center items-center">
            <Link href="/features/name" className={cn(buttonVariants({ variant: 'primary', size: 'lg' }))}>
              Start Analysis
              <ArrowRight className="w-5 h-5 ml-2" />
            </Link>
            <Link
              href="/features/packaging"
              className={cn(buttonVariants({ variant: 'outline', size: 'lg' }))}
            >
              <Play className="w-5 h-5 mr-2" />
              Watch Demo
            </Link>
          </div>
        </div>

        {/* Stats */}
        <div className="max-w-5xl mx-auto mt-20 grid grid-cols-2 md:grid-cols-4 gap-4 fade-in-delay-1">
          {stats.map((stat) => (
            <div key={stat.label} className="glass-panel p-6 text-center">
              <div className="text-3xl md:text-4xl font-display font-bold text-foreground mb-1">
                {stat.value}
              </div>
              <p className="text-sm text-muted-foreground">{stat.label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features bento */}
      <section id="features" className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-14 fade-in-delay-2">
            <h2 className="text-3xl md:text-4xl font-display font-bold mb-4">Powerful features</h2>
            <p className="text-muted-foreground text-lg max-w-xl mx-auto">
              Comprehensive pharmaceutical analysis powered by cutting-edge AI
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 fade-in-delay-3">
            {features.map(({ href, title, description, icon: Icon }) => (
              <Link key={href} href={href} className="feature-card group block h-full">
                <div className="w-11 h-11 rounded-lg bg-primary/10 border border-primary/20 flex items-center justify-center mb-4 group-hover:border-primary/40 transition-colors">
                  <Icon className="w-5 h-5 text-primary" />
                </div>
                <h3 className="font-display font-semibold text-lg mb-2">{title}</h3>
                <p className="text-sm text-muted-foreground mb-4 leading-relaxed">{description}</p>
                <span className="inline-flex items-center text-sm font-medium text-primary">
                  Learn more
                  <ArrowRight className="w-4 h-4 ml-1 group-hover:translate-x-0.5 transition-transform" />
                </span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* About */}
      <section id="about" className="py-24 px-4 sm:px-6 lg:px-8 border-y border-border/80 relative overflow-hidden">
        {/* Subtle background glow */}
        <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-accent/5 pointer-events-none" />

        <div className="max-w-7xl mx-auto relative">
          {/* Section label */}
          <div className="flex justify-center mb-6">
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-primary/30 bg-primary/10 text-xs font-semibold text-primary uppercase tracking-widest">
              <ShieldCheck className="w-3.5 h-3.5" />
              About PharmaGuard
            </span>
          </div>

          <div className="grid lg:grid-cols-2 gap-16 items-center">
            {/* Left — mission */}
            <div>
              <h2 className="text-3xl md:text-4xl font-display font-bold mb-6 leading-tight">
                Built for{' '}
                <span className="text-gradient">safer medicines</span>{' '}
                in South Africa
              </h2>
              <p className="text-foreground/80 text-lg leading-relaxed mb-6">
                PharmaGuard is an AI-powered pharmaceutical similarity detection platform
                that helps regulatory teams identify Look-Alike Sound-Alike (LASA) risks,
                verify label compliance, and detect counterfeit packaging — before products
                reach patients.
              </p>
              <p className="text-foreground/70 leading-relaxed mb-8">
                Developed to support South Africa&apos;s medicines regulatory framework, our
                platform combines computer vision, natural language processing, and
                explainable AI to provide traceable, audit-ready risk assessments that
                stand up to regulatory scrutiny.
              </p>

              {/* Value props */}
              <div className="space-y-4">
                {[
                  {
                    icon: ShieldCheck,
                    title: 'Regulatory-grade analysis',
                    text: 'Every risk score is explainable and backed by cited regulatory guidelines.',
                  },
                  {
                    icon: TrendingUp,
                    title: 'Continuous surveillance',
                    text: 'Automated nightly scans flag new LASA risks as the product catalog grows.',
                  },
                  {
                    icon: Users,
                    title: 'Built for teams',
                    text: 'Audit logs, monitoring dashboards, and digest reports for compliance workflows.',
                  },
                ].map(({ icon: Icon, title, text }) => (
                  <div key={title} className="flex gap-4">
                    <div className="w-9 h-9 rounded-lg bg-primary/10 border border-primary/20 flex items-center justify-center shrink-0 mt-0.5">
                      <Icon className="w-4 h-4 text-primary" />
                    </div>
                    <div>
                      <p className="font-semibold text-foreground mb-0.5">{title}</p>
                      <p className="text-sm text-foreground/60 leading-relaxed">{text}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Right — tech stack + quick stats */}
            <div className="space-y-8">
              {/* Mini stat cards */}
              <div className="grid grid-cols-2 gap-4">
                {stats.map((stat) => (
                  <div key={stat.label} className="glass-panel p-5 text-center">
                    <div className="text-2xl md:text-3xl font-display font-bold text-primary mb-1">
                      {stat.value}
                    </div>
                    <p className="text-sm font-medium text-foreground/70">{stat.label}</p>
                  </div>
                ))}
              </div>

              {/* Tech stack */}
              <div className="glass-panel p-6">
                <p className="text-xs font-semibold text-foreground/50 uppercase tracking-widest mb-4">
                  Powered by
                </p>
                <div className="flex flex-wrap gap-2">
                  {techStack.map((tech) => (
                    <span
                      key={tech}
                      className="px-3 py-1.5 rounded-md border border-border bg-secondary text-sm font-medium text-foreground"
                    >
                      {tech}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          <Card className="border-primary/20 bg-card/80 overflow-hidden relative">
            <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-accent/5 pointer-events-none" />
            <CardHeader className="text-center relative">
              <CardTitle className="text-3xl md:text-4xl font-display">Ready to get started?</CardTitle>
              <CardDescription className="text-base max-w-lg mx-auto">
                Join leading pharmaceutical companies in ensuring product safety and regulatory
                compliance.
              </CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col sm:flex-row gap-3 justify-center pb-8 relative">
              <Link href="/features/name" className={cn(buttonVariants({ variant: 'primary', size: 'lg' }))}>
                Start Free Trial
              </Link>
              <Link href="/features" className={cn(buttonVariants({ variant: 'outline', size: 'lg' }))}>
                Explore Features
              </Link>
            </CardContent>
          </Card>
        </div>
      </section>
    </PageShell>
  );
}

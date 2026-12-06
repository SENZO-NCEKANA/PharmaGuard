import Link from 'next/link';
import {
  ArrowRight,
  BarChart3,
  Database,
  Eye,
  FileSearch,
  Package,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import PageShell from '@/components/layout/PageShell';
import { buttonVariants } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

// How a name check is scored. The numbers come from backend/app/nlp/similarity.py.
const scoring = [
  { value: '35%', label: 'Sound' },
  { value: '35%', label: 'Spelling' },
  { value: '30%', label: 'Meaning' },
  { value: '75+', label: 'Counts as high risk' },
];

const features = [
  {
    href: '/features/name',
    title: 'Name Analysis',
    description: 'Compares a new medicine name with existing ones by sound, spelling and meaning.',
    icon: FileSearch,
  },
  {
    href: '/features/packaging',
    title: 'Packaging Analysis',
    description: 'Reads the text on two packaging photos, checks each label for required details and compares the two.',
    icon: Package,
  },
  {
    href: '/features/risk',
    title: 'Risk Assessment',
    description: 'Classifies a product and suggests a risk category, with a confidence score.',
    icon: BarChart3,
  },
  {
    href: '/features/surveillance',
    title: 'Surveillance',
    description: 'Checks one product against a list of others for names that are easy to confuse.',
    icon: Eye,
  },
];

const techStack = ['Next.js', 'FastAPI', 'PostgreSQL', 'Sentence Transformers', 'PyTorch', 'Tesseract OCR'];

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
            Flags medicine names and packaging that are easy to confuse, for a pharmacist or regulatory
            team to review.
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
              <Package className="w-5 h-5 mr-2" />
              Compare Packaging
            </Link>
          </div>
        </div>

        {/* Scoring */}
        <p className="mt-20 mb-4 text-center text-sm text-muted-foreground fade-in-delay-1">
          How a name check is scored, out of 100
        </p>
        <div className="max-w-5xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-4 fade-in-delay-1">
          {scoring.map((stat) => (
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
            <h2 className="text-3xl md:text-4xl font-display font-bold mb-4">What it does</h2>
            <p className="text-muted-foreground text-lg max-w-xl mx-auto">
              Four checks for medicine names, packaging and product details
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
                PharmaGuard looks for Look-Alike Sound-Alike (LASA) risks: medicines whose names
                or packaging are similar enough to be mixed up.
              </p>
              <p className="text-foreground/70 leading-relaxed mb-8">
                It is a personal project and a decision-support tool. It points out possible
                problems, and a qualified person decides what to do about them.
              </p>

              {/* Value props */}
              <div className="space-y-4">
                {[
                  {
                    icon: ShieldCheck,
                    title: 'A score and a risk level',
                    text: 'Each match shows how similar the names are and how risky that is, with recommendations.',
                  },
                  {
                    icon: TrendingUp,
                    title: 'Nightly scan',
                    text: 'A scheduled job compares all saved products and flags names that are too close.',
                  },
                  {
                    icon: Database,
                    title: 'Saved results',
                    text: 'Every check is stored in PostgreSQL, and a dashboard shows the scheduled reports.',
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

            {/* Right — tech stack */}
            <div>
              <div className="glass-panel p-6">
                <p className="text-xs font-semibold text-foreground/50 uppercase tracking-widest mb-4">
                  Built with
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
              <CardTitle className="text-3xl md:text-4xl font-display">Try it with a medicine name</CardTitle>
              <CardDescription className="text-base max-w-lg mx-auto">
                Enter a new name and a few existing ones, and see which are too close.
              </CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col sm:flex-row gap-3 justify-center pb-8 relative">
              <Link href="/features/name" className={cn(buttonVariants({ variant: 'primary', size: 'lg' }))}>
                Check a Name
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

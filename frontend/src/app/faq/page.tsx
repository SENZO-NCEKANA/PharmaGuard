import Link from 'next/link';
import { ArrowRight } from 'lucide-react';
import ContentPage from '@/components/layout/ContentPage';
import { buttonVariants } from '@/components/ui/button';
import { FAQ_CATEGORIES, faqItems } from '@/content/faq';
import { cn } from '@/lib/utils';

const toolLinks = [
  { href: '/features/name', label: 'Name Analysis' },
  { href: '/features/packaging', label: 'Packaging Analysis' },
  { href: '/features/risk', label: 'Risk Assessment' },
  { href: '/features/surveillance', label: 'Surveillance' },
];

export default function FaqPage() {
  return (
    <ContentPage
      title="Frequently asked questions"
      subtitle="Answers for regulatory teams, quality assurance, and pharmacy professionals using PharmaGuard."
    >
      <div className="space-y-12">
        {FAQ_CATEGORIES.map((category) => {
          const items = faqItems.filter((item) => item.category === category);
          if (items.length === 0) return null;

          return (
            <section key={category}>
              <h2 className="text-xl font-display font-semibold mb-4">{category}</h2>
              <div className="space-y-2">
                {items.map((item) => (
                  <details
                    key={item.question}
                    className="group rounded-xl border border-border bg-card/50 open:border-primary/30 transition-colors"
                  >
                    <summary className="cursor-pointer list-none px-5 py-4 font-medium text-foreground flex items-center justify-between gap-4 [&::-webkit-details-marker]:hidden">
                      {item.question}
                      <span className="text-muted-foreground text-sm shrink-0 group-open:rotate-45 transition-transform">
                        +
                      </span>
                    </summary>
                    <div className="px-5 pb-4 text-muted-foreground leading-relaxed border-t border-border/80 pt-3">
                      {item.answer}
                      {item.category === 'Data & privacy' && item.question.includes('data I submit') && (
                        <p className="mt-3">
                          <Link href="/privacy" className="text-primary hover:underline font-medium">
                            Read our Privacy Policy
                          </Link>
                        </p>
                      )}
                    </div>
                  </details>
                ))}
              </div>
            </section>
          );
        })}

        <section className="rounded-xl border border-border bg-card/50 p-6">
          <h2 className="text-lg font-display font-semibold mb-3">Analysis tools</h2>
          <p className="text-sm text-muted-foreground mb-4">
            Open a tool directly from the list below.
          </p>
          <ul className="grid sm:grid-cols-2 gap-2">
            {toolLinks.map(({ href, label }) => (
              <li key={href}>
                <Link
                  href={href}
                  className="text-sm text-primary hover:underline inline-flex items-center gap-1"
                >
                  {label}
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </li>
            ))}
          </ul>
        </section>

        <section className="text-center pt-4 border-t border-border/80">
          <p className="text-sm text-muted-foreground mb-4">
            Legal information:{' '}
            <Link href="/privacy" className="text-primary hover:underline">
              Privacy
            </Link>
            {' · '}
            <Link href="/terms" className="text-primary hover:underline">
              Terms
            </Link>
            {' · '}
            <Link href="/security" className="text-primary hover:underline">
              Security
            </Link>
          </p>
          <Link href="/features/name" className={cn(buttonVariants({ variant: 'primary', size: 'lg' }))}>
            Start your first analysis
            <ArrowRight className="w-5 h-5 ml-2" />
          </Link>
        </section>
      </div>
    </ContentPage>
  );
}

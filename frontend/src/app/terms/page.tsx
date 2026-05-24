import Link from 'next/link';
import ContentPage from '@/components/layout/ContentPage';
import LegalSections from '@/components/layout/LegalSections';
import { termsOfUse } from '@/content/legal';

export default function TermsPage() {
  const doc = termsOfUse;
  return (
    <ContentPage title={doc.title} subtitle={doc.subtitle} lastUpdated={doc.lastUpdated}>
      <LegalSections sections={doc.sections} />
      <p className="mt-12 text-sm text-muted-foreground border-t border-border/80 pt-8">
        See also our{' '}
        <Link href="/privacy" className="text-primary hover:underline">
          Privacy Policy
        </Link>{' '}
        and{' '}
        <Link href="/faq" className="text-primary hover:underline">
          FAQ
        </Link>
        .
      </p>
    </ContentPage>
  );
}

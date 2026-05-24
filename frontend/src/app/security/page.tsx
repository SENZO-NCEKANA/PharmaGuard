import Link from 'next/link';
import ContentPage from '@/components/layout/ContentPage';
import LegalSections from '@/components/layout/LegalSections';
import { securityPolicy } from '@/content/legal';

export default function SecurityPage() {
  const doc = securityPolicy;
  return (
    <ContentPage title={doc.title} subtitle={doc.subtitle} lastUpdated={doc.lastUpdated}>
      <LegalSections sections={doc.sections} />
      <p className="mt-12 text-sm text-muted-foreground border-t border-border/80 pt-8">
        Related:{' '}
        <Link href="/privacy" className="text-primary hover:underline">
          Privacy Policy
        </Link>
        {' · '}
        <Link href="/terms" className="text-primary hover:underline">
          Terms of Use
        </Link>
      </p>
    </ContentPage>
  );
}

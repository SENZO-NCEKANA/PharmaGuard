import Link from 'next/link';
import ContentPage from '@/components/layout/ContentPage';
import LegalSections from '@/components/layout/LegalSections';
import { privacyPolicy } from '@/content/legal';

export default function PrivacyPage() {
  const doc = privacyPolicy;
  return (
    <ContentPage title={doc.title} subtitle={doc.subtitle} lastUpdated={doc.lastUpdated}>
      <LegalSections sections={doc.sections} />
      <p className="mt-12 text-sm text-muted-foreground border-t border-border/80 pt-8">
        Questions? See our{' '}
        <Link href="/faq" className="text-primary hover:underline">
          FAQ
        </Link>{' '}
        or review our{' '}
        <Link href="/security" className="text-primary hover:underline">
          Security
        </Link>{' '}
        page.
      </p>
    </ContentPage>
  );
}

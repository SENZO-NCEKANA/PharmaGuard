import type { Metadata, Viewport } from 'next';
import { Inter, Poppins } from 'next/font/google';
import { Providers } from '@/components/theme/Providers';
import './globals.css';

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
});

const poppins = Poppins({
  weight: ['400', '500', '600', '700', '800'],
  subsets: ['latin'],
  variable: '--font-poppins',
  display: 'swap',
});

export const metadata: Metadata = {
  title: 'PharmaGuard AI - Pharmaceutical Similarity Detection',
  description:
    'AI-powered pharmaceutical similarity detection for South African regulatory compliance, counterfeit detection, and post-market surveillance.',
  keywords: [
    'pharmaceutical',
    'AI',
    'similarity detection',
    'South Africa',
    'compliance',
    'counterfeit detection',
  ],
  openGraph: {
    title: 'PharmaGuard AI',
    description: 'AI-powered pharmaceutical similarity detection for South African regulatory compliance',
    type: 'website',
    locale: 'en_ZA',
  },
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  maximumScale: 5,
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#ffffff' },
    { media: '(prefers-color-scheme: dark)', color: '#0a0a0f' },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning className={`dark ${inter.variable} ${poppins.variable}`}>
      <body className="font-sans antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}

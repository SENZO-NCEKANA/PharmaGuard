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
    'Flags medicine names and packaging that are easy to confuse, for a pharmacist or regulatory team to review.',
  keywords: [
    'pharmaceutical',
    'AI',
    'similarity detection',
    'South Africa',
    'look-alike sound-alike',
  ],
  openGraph: {
    title: 'PharmaGuard AI',
    description: 'Flags medicine names and packaging that are easy to confuse',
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

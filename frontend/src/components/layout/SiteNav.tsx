'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useState } from 'react';
import { Menu, Shield, X } from 'lucide-react';
import { ThemeToggle } from '@/components/theme/ThemeToggle';
import { buttonVariants } from '@/components/ui/button';
import { cn } from '@/lib/utils';

const navLinks = [
  { href: '/features', label: 'Features' },
  { href: '/dashboard', label: 'Dashboard' },
  { href: '/assistant', label: 'Assistant' },
  { href: '/faq', label: 'FAQ' },
  { href: '/#about', label: 'About' },
];

const linkClassName =
  'px-3 py-2 text-sm text-muted-foreground hover:text-foreground transition-colors rounded-md';

export default function SiteNav() {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 glass-nav">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link href="/" className="flex items-center gap-2.5 group">
            <div className="w-9 h-9 rounded-lg bg-primary/10 border border-primary/30 flex items-center justify-center group-hover:border-primary/50 transition-colors">
              <Shield className="w-5 h-5 text-primary" />
            </div>
            <span className="font-display text-lg font-semibold tracking-tight">
              Pharma<span className="text-primary">Guard</span>
            </span>
          </Link>

          <div className="hidden md:flex items-center gap-1">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={cn(
                  linkClassName,
                  (pathname === link.href ||
                    (link.href !== '/#about' && pathname.startsWith(link.href + '/')) ||
                    (link.href === '/features' && pathname.startsWith('/features')) ||
                    (link.href === '/dashboard' && pathname.startsWith('/dashboard'))) &&
                    'text-foreground bg-secondary'
                )}
              >
                {link.label}
              </Link>
            ))}
            <ThemeToggle />
            <Link
              href="/features/name"
              className={cn(buttonVariants({ variant: 'primary', size: 'sm' }), 'ml-2')}
            >
              Get Started
            </Link>
          </div>

          <div className="flex md:hidden items-center gap-2">
            <ThemeToggle />
            <button
              type="button"
              className={cn(buttonVariants({ variant: 'ghost', size: 'sm' }), 'w-9 h-9 p-0')}
              onClick={() => setMobileOpen(!mobileOpen)}
              aria-label="Toggle menu"
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>
        </div>

        {mobileOpen && (
          <div className="md:hidden pb-4 border-t border-border/80 mt-2 pt-4 space-y-1">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="block px-3 py-2 text-sm text-muted-foreground hover:text-foreground hover:bg-secondary rounded-md"
                onClick={() => setMobileOpen(false)}
              >
                {link.label}
              </Link>
            ))}
            <Link
              href="/features/name"
              className={cn(buttonVariants({ variant: 'primary' }), 'w-full mt-2 block text-center')}
              onClick={() => setMobileOpen(false)}
            >
              Get Started
            </Link>
          </div>
        )}
      </div>
    </nav>
  );
}

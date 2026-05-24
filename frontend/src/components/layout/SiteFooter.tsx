import Link from 'next/link';
import { Shield } from 'lucide-react';
import { Separator } from '@/components/ui/separator';
export default function SiteFooter() {
  return (
    <footer className="border-t border-border bg-card/50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          <div className="md:col-span-1">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 rounded-lg bg-primary/10 border border-primary/30 flex items-center justify-center">
                <Shield className="w-4 h-4 text-primary" />
              </div>
              <span className="font-display font-semibold">PharmaGuard</span>
            </div>
            <p className="text-sm text-muted-foreground leading-relaxed">
              AI-powered pharmaceutical similarity detection for South African regulatory compliance and patient safety.
            </p>
          </div>
          <div>
            <h3 className="text-sm font-semibold mb-4">Product</h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li><Link href="/features" className="hover:text-foreground transition-colors">Features</Link></li>
              <li><Link href="/features/name" className="hover:text-foreground transition-colors">Name Analysis</Link></li>
              <li><Link href="/features/packaging" className="hover:text-foreground transition-colors">Packaging</Link></li>
              <li><Link href="/assistant" className="hover:text-foreground transition-colors">Assistant</Link></li>
              <li><Link href="/faq" className="hover:text-foreground transition-colors">FAQ</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="text-sm font-semibold mb-4">Company</h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li><Link href="/#about" className="hover:text-foreground transition-colors">About</Link></li>
              <li><Link href="/faq" className="hover:text-foreground transition-colors">FAQ</Link></li>
              <li><Link href="/features" className="hover:text-foreground transition-colors">Platform</Link></li>
            </ul>
          </div>
          <div>
            <h3 className="text-sm font-semibold mb-4">Legal</h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li><Link href="/privacy" className="hover:text-foreground transition-colors">Privacy</Link></li>
              <li><Link href="/terms" className="hover:text-foreground transition-colors">Terms</Link></li>
              <li><Link href="/security" className="hover:text-foreground transition-colors">Security</Link></li>
            </ul>
          </div>
        </div>
        <Separator className="mb-8" />
        <p className="text-center text-sm text-muted-foreground">
          &copy; {new Date().getFullYear()} PharmaGuard AI. All rights reserved. | Made with Bob
        </p>
      </div>
    </footer>
  );
}

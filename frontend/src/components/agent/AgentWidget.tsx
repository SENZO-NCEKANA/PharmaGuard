'use client';

import { useState } from 'react';
import { usePathname } from 'next/navigation';
import { MessageCircle, X } from 'lucide-react';
import AgentChat from './AgentChat';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

export default function AgentWidget() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  if (pathname === '/assistant') {
    return null;
  }

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-[60] bg-black/40 md:bg-transparent md:pointer-events-none"
          aria-hidden={!open}
          onClick={() => setOpen(false)}
        />
      )}

      <div
        className={cn(
          'fixed z-[70] flex flex-col bg-card border border-border shadow-xl transition-all duration-200',
          open
            ? 'inset-4 md:inset-auto md:bottom-24 md:right-6 md:w-[400px] md:h-[520px] rounded-xl'
            : 'pointer-events-none opacity-0 md:opacity-0'
        )}
      >
        {open && (
          <>
            <div className="flex items-center justify-between px-4 py-3 border-b border-border shrink-0">
              <h2 className="font-display font-semibold text-sm">PharmaGuard Assistant</h2>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="w-8 h-8 p-0"
                onClick={() => setOpen(false)}
                aria-label="Close assistant"
              >
                <X className="w-4 h-4" />
              </Button>
            </div>
            <div className="flex-1 p-4 min-h-0 flex flex-col">
              <AgentChat compact className="flex-1 min-h-0" />
            </div>
          </>
        )}
      </div>

      <Button
        type="button"
        variant="primary"
        className={cn(
          'fixed bottom-6 right-6 z-[70] w-14 h-14 rounded-full shadow-lg p-0',
          open && 'md:hidden'
        )}
        onClick={() => setOpen((v) => !v)}
        aria-label={open ? 'Close assistant' : 'Open assistant'}
      >
        {open ? <X className="w-6 h-6" /> : <MessageCircle className="w-6 h-6" />}
      </Button>
    </>
  );
}

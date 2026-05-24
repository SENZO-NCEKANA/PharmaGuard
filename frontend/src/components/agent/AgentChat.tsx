'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { Loader2, Send } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { getApiErrorMessage, sendAgentMessage } from '@/lib/api';
import type { ChatMessage } from '@/lib/agent-types';
import { cn } from '@/lib/utils';

const SEED_ASSISTANT_GREETING =
  "Hello! I'm the PharmaGuard assistant. Ask me about name analysis, packaging comparison, label compliance, risk assessment, or how to use the platform.";

/** Exclude UI-only seed greeting so Gemini history starts with a user turn. */
function messagesForApi(messages: ChatMessage[]): ChatMessage[] {
  const turns = messages.filter((m) => m.role === 'user' || m.role === 'assistant');
  const firstUserIdx = turns.findIndex((m) => m.role === 'user');
  if (firstUserIdx <= 0) return turns;
  return turns.slice(firstUserIdx);
}

function formatReply(text: string) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return (
        <strong key={i} className="font-semibold text-foreground">
          {part.slice(2, -2)}
        </strong>
      );
    }
    return <span key={i}>{part}</span>;
  });
}

interface AgentChatProps {
  className?: string;
  compact?: boolean;
}

export default function AgentChat({ className, compact = false }: AgentChatProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      content: SEED_ASSISTANT_GREETING,
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = useCallback(async () => {
    const text = input.trim();
    if (!text || loading) return;

    const userMessage: ChatMessage = { role: 'user', content: text };
    const nextMessages = [...messages, userMessage];
    setMessages(nextMessages);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      const { reply } = await sendAgentMessage(messagesForApi(nextMessages).slice(-20));
      setMessages((prev) => [...prev, { role: 'assistant', content: reply }]);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [input, loading, messages]);

  return (
    <div className={cn('flex flex-col', compact ? 'h-full min-h-0' : 'h-[min(70vh,640px)]', className)}>
      <div className="mb-3 shrink-0" />

      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto rounded-xl border border-border bg-card/50 p-4 space-y-4 min-h-0"
      >
        {messages.map((msg, i) => (
          <div
            key={`${msg.role}-${i}`}
            className={cn(
              'max-w-[90%] rounded-xl px-4 py-3 text-sm leading-relaxed',
              msg.role === 'user'
                ? 'ml-auto bg-primary text-primary-foreground'
                : 'mr-auto bg-secondary text-secondary-foreground border border-border/80'
            )}
          >
            <div className="whitespace-pre-wrap">{formatReply(msg.content)}</div>
          </div>
        ))}
        {loading && (
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="w-4 h-4 animate-spin" />
            Thinking…
          </div>
        )}
      </div>

      {error && <p className="text-sm text-destructive mt-2 shrink-0">{error}</p>}

      <div className="mt-3 flex gap-2 shrink-0">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              void handleSend();
            }
          }}
          placeholder="Ask about compliance, features, or labeling…"
          rows={compact ? 2 : 3}
          className="flex-1 resize-none rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/30"
          disabled={loading}
        />
        <Button
          type="button"
          variant="primary"
          size="sm"
          className="shrink-0 self-end"
          onClick={() => void handleSend()}
          disabled={loading || !input.trim()}
          aria-label="Send message"
        >
          <Send className="w-4 h-4" />
        </Button>
      </div>

      <p className="text-xs text-muted-foreground mt-2 shrink-0">
        Decision-support only. Not medical or legal advice. Verify with qualified professionals.
      </p>
    </div>
  );
}

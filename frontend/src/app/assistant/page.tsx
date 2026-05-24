import PageShell from '@/components/layout/PageShell';
import AgentChat from '@/components/agent/AgentChat';

export default function AssistantPage() {
  return (
    <PageShell>
      <div className="pt-24 pb-16 px-4 sm:px-6 lg:px-8 max-w-3xl mx-auto">
        <header className="mb-8">
          <h1 className="text-3xl md:text-4xl font-display font-bold mb-3">AI Assistant</h1>
          <p className="text-muted-foreground leading-relaxed">
            Ask about pharmaceutical similarity, label compliance, South African regulatory workflows, and how to
            use PharmaGuard tools.
          </p>
        </header>
        <AgentChat />
      </div>
    </PageShell>
  );
}

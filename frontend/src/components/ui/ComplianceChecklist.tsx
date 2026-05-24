import { AlertTriangle, CheckCircle2 } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import type { ComplianceItem, LabelComplianceResult } from '@/lib/analysis-types';

function ComplianceRow({ item }: { item: ComplianceItem }) {
  const found = item.status === 'found';
  return (
    <li className="flex items-start justify-between gap-3 py-2 border-b border-border/60 last:border-0">
      <span className="text-sm text-foreground">{item.label}</span>
      <Badge variant={found ? 'success' : 'warning'} className="shrink-0">
        {found ? (
          <>
            <CheckCircle2 className="w-3 h-3 mr-1 inline" />
            Found
          </>
        ) : (
          <>
            <AlertTriangle className="w-3 h-3 mr-1 inline" />
            Missing
          </>
        )}
      </Badge>
    </li>
  );
}

function ComplianceSection({
  title,
  items,
}: {
  title: string;
  items: ComplianceItem[];
}) {
  if (!items.length) return null;
  const found = items.filter((i) => i.status === 'found').length;
  return (
    <div>
      <h4 className="text-sm font-semibold text-foreground mb-2">
        {title}
        <span className="text-muted-foreground font-normal ml-2">
          ({found} of {items.length} found)
        </span>
      </h4>
      <ul>
        {items.map((item) => (
          <ComplianceRow key={item.id} item={item} />
        ))}
      </ul>
    </div>
  );
}

interface ComplianceChecklistProps {
  title: string;
  compliance: LabelComplianceResult;
}

export default function ComplianceChecklist({ title, compliance }: ComplianceChecklistProps) {
  const { summary, required_labeling, safety_warnings } = compliance;

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">{title}</CardTitle>
        <CardDescription>
          {summary.found} of {summary.total} compliance items found on label
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <ComplianceSection title="Required labeling" items={required_labeling} />
        {safety_warnings && safety_warnings.length > 0 && (
          <ComplianceSection title="Paracetamol safety warnings" items={safety_warnings} />
        )}
      </CardContent>
    </Card>
  );
}

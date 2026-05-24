import type { LegalSection } from '@/content/legal';

interface LegalSectionsProps {
  sections: LegalSection[];
}

export default function LegalSections({ sections }: LegalSectionsProps) {
  return (
    <div className="space-y-10">
      {sections.map((section) => (
        <section key={section.title}>
          <h2 className="text-xl font-display font-semibold mb-3">{section.title}</h2>
          <div className="space-y-3 text-muted-foreground leading-relaxed">
            {section.paragraphs.map((paragraph) => (
              <p key={paragraph.slice(0, 48)}>{paragraph}</p>
            ))}
            {section.bullets && (
              <ul className="list-disc pl-5 space-y-2">
                {section.bullets.map((bullet) => (
                  <li key={bullet.slice(0, 48)}>{bullet}</li>
                ))}
              </ul>
            )}
          </div>
        </section>
      ))}
    </div>
  );
}

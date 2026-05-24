export type LegalSection = {
  title: string;
  paragraphs: string[];
  bullets?: string[];
};

export type LegalDocumentContent = {
  title: string;
  subtitle: string;
  lastUpdated: string;
  sections: LegalSection[];
};

export const LEGAL_LAST_UPDATED = 'May 17, 2026';

export const privacyPolicy: LegalDocumentContent = {
  title: 'Privacy Policy',
  subtitle: 'How PharmaGuard handles information you submit through this website.',
  lastUpdated: LEGAL_LAST_UPDATED,
  sections: [
    {
      title: 'Overview',
      paragraphs: [
        'PharmaGuard AI ("we", "the platform") provides pharmaceutical similarity analysis through this web application. This policy describes what information may be collected when you use the site and how it is used in the current demo and local-deployment setup.',
      ],
    },
    {
      title: 'Information we process',
      paragraphs: ['When you use an analysis tool, you may submit:'],
      bullets: [
        'Product names and text descriptions',
        'Packaging descriptions entered as text',
        'Packaging images uploaded for OCR and visual comparison',
        'Technical data such as browser type and request timestamps (standard web server logs, if enabled on your deployment)',
      ],
    },
    {
      title: 'How we use information',
      paragraphs: [
        'Submitted data is used solely to run the analysis you requested and display results in your browser. We do not sell personal information. We do not use your submissions for third-party advertising in this application.',
        'If your organisation deploys PharmaGuard with additional logging, analytics, or databases, those practices are governed by your operator\'s policies in addition to this notice.',
      ],
    },
    {
      title: 'Data retention',
      paragraphs: [
        'In the default local/demo configuration, analysis inputs are processed to generate a response and are not designed for long-term retention on the platform. Backend logs or optional database features, if enabled by your administrator, may retain data for a limited period for debugging or audit purposes.',
      ],
    },
    {
      title: 'Sharing',
      paragraphs: [
        'We do not share your analysis inputs with third parties except as required to operate the service (for example, sending requests to the configured analysis API on your network) or as required by law.',
        'If you use cloud AI providers in a production deployment, your administrator should disclose which subprocessors receive data.',
      ],
    },
    {
      title: 'Your choices',
      paragraphs: [
        'Do not submit confidential, patient-identifiable, or proprietary information unless your organisation has approved this environment for that purpose. For questions about data handled in your deployment, contact the team that operates your PharmaGuard instance.',
      ],
    },
    {
      title: 'Changes',
      paragraphs: [
        'We may update this policy as the product evolves. The "Last updated" date at the top of this page will reflect the latest version.',
      ],
    },
  ],
};

export const termsOfUse: LegalDocumentContent = {
  title: 'Terms of Use',
  subtitle: 'Rules for using the PharmaGuard website and analysis tools.',
  lastUpdated: LEGAL_LAST_UPDATED,
  sections: [
    {
      title: 'Acceptance',
      paragraphs: [
        'By accessing or using PharmaGuard, you agree to these Terms of Use. If you do not agree, do not use the platform.',
      ],
    },
    {
      title: 'Service description',
      paragraphs: [
        'PharmaGuard provides AI-assisted similarity detection for pharmaceutical names and packaging. The platform is offered as decision-support software. Current releases may operate in demo or evaluation mode with simulated or limited backend capabilities.',
      ],
    },
    {
      title: 'Not medical or legal advice',
      paragraphs: [
        'Outputs from PharmaGuard are analytical aids only. They are not medical advice, legal advice, regulatory approval, or a substitute for professional judgment. You are solely responsible for how you use results in compliance, clinical, or commercial decisions.',
      ],
    },
    {
      title: 'Acceptable use',
      paragraphs: ['You agree not to:'],
      bullets: [
        'Use the platform for unlawful purposes or to infringe others\' rights',
        'Submit malware, attempt unauthorized access, or disrupt the service',
        'Misrepresent analysis results as official regulatory determinations',
        'Upload content you do not have the right to use',
      ],
    },
    {
      title: 'Disclaimer of warranties',
      paragraphs: [
        'The platform is provided "as is" without warranties of any kind, express or implied, including accuracy, completeness, or fitness for a particular purpose. Similarity scores and classifications may contain errors; human review is required.',
      ],
    },
    {
      title: 'Limitation of liability',
      paragraphs: [
        'To the fullest extent permitted by law, PharmaGuard AI and its contributors are not liable for indirect, incidental, special, or consequential damages arising from use of the platform, including regulatory actions, product recalls, or patient harm related to decisions made using or despite platform outputs.',
      ],
    },
    {
      title: 'Intellectual property',
      paragraphs: [
        'The PharmaGuard name, branding, and software are protected by applicable intellectual property laws. You may not copy or redistribute the application except as permitted by your licence or deployment agreement.',
      ],
    },
    {
      title: 'Changes and termination',
      paragraphs: [
        'We may modify these terms or discontinue features at any time. Continued use after changes constitutes acceptance of the updated terms.',
      ],
    },
  ],
};

export const securityPolicy: LegalDocumentContent = {
  title: 'Security',
  subtitle: 'How we approach protecting data in transit and on your deployment.',
  lastUpdated: LEGAL_LAST_UPDATED,
  sections: [
    {
      title: 'Overview',
      paragraphs: [
        'PharmaGuard is designed for professional environments where pharmaceutical and regulatory data may be sensitive. Security practices depend on how you deploy the frontend and backend; this page describes the intended model for typical setups.',
      ],
    },
    {
      title: 'Data in transit',
      paragraphs: [
        'Analysis requests from the browser are sent to the configured API URL (by default http://localhost:8000 in development). For production, operators should serve the frontend and API over HTTPS with valid TLS certificates to encrypt data in transit.',
      ],
    },
    {
      title: 'Local and demo deployments',
      paragraphs: [
        'When running locally, data typically remains on your machine or internal network. Demo mode may use mock services that do not call external AI providers. Confirm your backend configuration (.env) before processing real proprietary data.',
      ],
    },
    {
      title: 'Uploaded images',
      paragraphs: [
        'Packaging images are transmitted to the backend for OCR and comparison. Validate file types and sizes on the server. Restrict network access to the API so only authorized clients can submit analyses.',
      ],
    },
    {
      title: 'Access control',
      paragraphs: [
        'The public website version does not include user authentication. Production deployments should add network controls, API keys, or identity management as required by your organisation\'s security policy.',
      ],
    },
    {
      title: 'Reporting issues',
      paragraphs: [
        'If you discover a security vulnerability in a deployment you operate, report it to your internal security team or the maintainers of that instance. Do not publicly disclose exploitable details before a fix is available.',
      ],
    },
  ],
};

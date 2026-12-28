import { beforeAll, describe, expect, it } from '@jest/globals';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import axios from 'axios';
import type { ComponentType } from 'react';

// What the backend sends. backend/tests/test_monitoring.py checks the scan's fields.
const replies: Record<string, unknown> = {
  '/products/': { items: [], total: 3, page: 1, page_size: 1, pages: 3 },
  '/monitoring/digest': {
    count: 2,
    reports: [
      {
        id: 'newest-scan',
        report_type: 'nightly_scan',
        created_at: '2026-12-07T02:00:00',
        success: true,
        result: { products_scanned: 3, pairs_flagged: 3, high_risk_count: 2 },
      },
      {
        id: 'older-scan',
        report_type: 'nightly_scan',
        created_at: '2026-12-06T02:00:00',
        success: true,
        result: { products_scanned: 2, pairs_flagged: 1, high_risk_count: 1 },
      },
    ],
  },
};

let DashboardOverview: ComponentType;

beforeAll(async () => {
  // Answer every request with a fixed reply instead of using the network.
  // Set this before loading the page: api.ts copies the axios defaults on import.
  axios.defaults.adapter = async (config) => ({
    data: replies[config.url ?? ''],
    status: 200,
    statusText: 'OK',
    headers: {},
    config,
  });
  DashboardOverview = (await import('./page')).default;
});

describe('Dashboard overview', () => {
  it('shows how many high-risk pairs the last scan found', async () => {
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={client}>
        <DashboardOverview />
      </QueryClientProvider>
    );

    const card = screen.getByText('High Risk Detections').parentElement as HTMLElement;
    expect(await within(card).findByText('2')).toBeTruthy();
  });
});

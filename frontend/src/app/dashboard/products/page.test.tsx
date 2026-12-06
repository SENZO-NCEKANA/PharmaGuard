import { beforeAll, describe, expect, it } from '@jest/globals';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen } from '@testing-library/react';
import axios from 'axios';
import type { ComponentType } from 'react';

const panado = {
  id: '3f0c8a52-7d0b-4d0e-9a53-6f6f3c1f2a10',
  product_name: 'Panado',
  active_ingredient: 'Paracetamol',
  strength: '500mg',
  manufacturer: 'Adcock Ingram',
};

// What the backend sends. backend/tests/test_products.py checks the same fields.
const replies: Record<string, unknown> = {
  '/products/': { items: [panado], total: 1, page: 1, page_size: 20, pages: 1 },
  '/products/search': {
    query: 'pana',
    results: [{ product: panado, score: null }],
    index_size: 0,
  },
};

let ProductsPage: ComponentType;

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
  ProductsPage = (await import('./page')).default;
});

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <ProductsPage />
    </QueryClientProvider>
  );
}

describe('Products page', () => {
  it('lists the products that the API sends', async () => {
    renderPage();

    expect(await screen.findByText('Panado')).toBeTruthy();
    expect(screen.queryByText('No products yet.')).toBeNull();
  });

  it('shows a dash when a search result has no score', async () => {
    renderPage();

    fireEvent.change(screen.getByPlaceholderText('Search products by name…'), {
      target: { value: 'pana' },
    });

    expect(await screen.findByText('—')).toBeTruthy();
    expect(screen.queryByText('0.0%')).toBeNull();
  });
});

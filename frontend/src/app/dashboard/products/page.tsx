'use client';

import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Plus, Search, X } from 'lucide-react';
import { getProducts, searchProducts, createProduct, type Product } from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { RiskBadge } from '@/components/ui/AnalysisResult';

function useDebounce<T>(value: T, delay: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(t);
  }, [value, delay]);
  return debounced;
}

function NewProductForm({ onClose, onCreated }: { onClose: () => void; onCreated: () => void }) {
  const [form, setForm] = useState<Omit<Product, 'id'>>({
    product_name: '',
    active_ingredient: '',
    strength: '',
    manufacturer: '',
  });
  const [error, setError] = useState('');

  const mut = useMutation({
    mutationFn: () => createProduct(form),
    onSuccess: () => { onCreated(); onClose(); },
    onError: (e: Error) => setError(e.message),
  });

  return (
    <div className="fixed inset-0 z-50 flex">
      <div className="flex-1 bg-black/50" onClick={onClose} />
      <div className="w-full max-w-md bg-card border-l border-border p-6 overflow-y-auto">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-lg font-semibold">New Product</h2>
          <button type="button" onClick={onClose} className="text-muted-foreground hover:text-foreground">
            <X className="w-5 h-5" />
          </button>
        </div>
        <div className="space-y-4">
          {(['product_name', 'active_ingredient', 'strength', 'manufacturer'] as const).map((field) => (
            <div key={field}>
              <label className="block text-sm font-medium mb-1 capitalize">
                {field.replace('_', ' ')}{field === 'product_name' || field === 'active_ingredient' ? ' *' : ''}
              </label>
              <Input
                value={form[field] ?? ''}
                onChange={(e) => setForm((f) => ({ ...f, [field]: e.target.value }))}
                placeholder={field.replace('_', ' ')}
              />
            </div>
          ))}
          {error && <p className="text-sm text-destructive">{error}</p>}
          <div className="flex gap-3 pt-2">
            <Button variant="outline" className="flex-1" onClick={onClose}>Cancel</Button>
            <Button
              variant="primary"
              className="flex-1"
              onClick={() => mut.mutate()}
              disabled={mut.isPending || !form.product_name || !form.active_ingredient}
            >
              {mut.isPending ? 'Saving…' : 'Create'}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function ProductsPage() {
  const qc = useQueryClient();
  const [query, setQuery] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [page, setPage] = useState(0);
  const limit = 20;
  const debouncedQuery = useDebounce(query, 300);

  const listQ = useQuery({
    queryKey: ['products', 'list', page],
    queryFn: () => getProducts(page * limit, limit),
    enabled: !debouncedQuery,
  });

  const searchQ = useQuery({
    queryKey: ['products', 'search', debouncedQuery],
    queryFn: () => searchProducts(debouncedQuery),
    enabled: !!debouncedQuery,
  });

  const isSearching = !!debouncedQuery;
  const products: Product[] = isSearching
    ? (searchQ.data?.results.map((r) => r.product) ?? [])
    : (listQ.data?.items ?? []);
  const total = isSearching ? products.length : (listQ.data?.total ?? 0);
  const loading = isSearching ? searchQ.isLoading : listQ.isLoading;

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-semibold">Products</h1>
          <p className="text-muted-foreground text-sm mt-1">
            {total} product{total !== 1 ? 's' : ''}
            {isSearching && searchQ.data && ` — index size: ${searchQ.data.index_size}`}
          </p>
        </div>
        <Button variant="primary" className="gap-2" onClick={() => setShowForm(true)}>
          <Plus className="w-4 h-4" /> New Product
        </Button>
      </div>

      <div className="relative mb-6">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground pointer-events-none" />
        <Input
          className="pl-9 pr-9"
          placeholder="Search products by name…"
          value={query}
          onChange={(e) => { setQuery(e.target.value); setPage(0); }}
        />
        {query && (
          <button
            type="button"
            className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
            onClick={() => setQuery('')}
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </div>

      <Card>
        <CardContent className="p-0">
          {loading ? (
            <div className="py-12 text-center text-sm text-muted-foreground">Loading…</div>
          ) : products.length === 0 ? (
            <div className="py-12 text-center text-sm text-muted-foreground">
              {isSearching ? `No products matching "${debouncedQuery}"` : 'No products yet.'}
            </div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border">
                      <th className="text-left px-6 py-3 font-medium text-muted-foreground">Product</th>
                      <th className="text-left px-6 py-3 font-medium text-muted-foreground">Active Ingredient</th>
                      <th className="text-left px-6 py-3 font-medium text-muted-foreground">Strength</th>
                      <th className="text-left px-6 py-3 font-medium text-muted-foreground">Manufacturer</th>
                      {isSearching && (
                        <th className="text-left px-6 py-3 font-medium text-muted-foreground">Score</th>
                      )}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {(isSearching ? searchQ.data!.results : products.map((p) => ({ product: p, score: null }))).map(
                      (row, i) => {
                        const p = 'product' in row ? row.product : row as Product;
                        const score = 'score' in row ? row.score : null;
                        return (
                          <tr key={p.id ?? i} className="hover:bg-secondary/30 transition-colors">
                            <td className="px-6 py-3 font-medium">{p.product_name}</td>
                            <td className="px-6 py-3 text-muted-foreground">{p.active_ingredient}</td>
                            <td className="px-6 py-3 text-muted-foreground">{p.strength ?? '—'}</td>
                            <td className="px-6 py-3 text-muted-foreground">{p.manufacturer ?? '—'}</td>
                            {isSearching && (
                              <td className="px-6 py-3">
                                {score === null ? (
                                  '—'
                                ) : (
                                  <Badge variant="default">{(score * 100).toFixed(1)}%</Badge>
                                )}
                              </td>
                            )}
                          </tr>
                        );
                      }
                    )}
                  </tbody>
                </table>
              </div>

              {!isSearching && total > limit && (
                <div className="flex items-center justify-between px-6 py-4 border-t border-border">
                  <span className="text-sm text-muted-foreground">
                    Page {page + 1} of {Math.ceil(total / limit)}
                  </span>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" disabled={page === 0} onClick={() => setPage(page - 1)}>
                      Previous
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={(page + 1) * limit >= total}
                      onClick={() => setPage(page + 1)}
                    >
                      Next
                    </Button>
                  </div>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>

      {showForm && (
        <NewProductForm
          onClose={() => setShowForm(false)}
          onCreated={() => qc.invalidateQueries({ queryKey: ['products'] })}
        />
      )}
    </div>
  );
}

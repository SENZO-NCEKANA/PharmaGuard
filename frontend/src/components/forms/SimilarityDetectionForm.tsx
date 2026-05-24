'use client';

import { useState } from 'react';
import { useFieldArray, useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Plus, Trash2 } from 'lucide-react';
import { FormField, Input, Textarea } from './FormField';
import AnalysisResult, { ResultList, RiskBadge } from '../ui/AnalysisResult';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { detectSimilarity, getApiErrorMessage } from '@/lib/api';
import type { SimilarityDetectionResponse } from '@/lib/analysis-types';

const schema = z.object({
  product_name: z.string().min(1, 'Product name is required'),
  product_description: z.string().min(1, 'Description is required'),
  existing_products: z
    .array(
      z.object({
        name: z.string().min(1, 'Name is required'),
        description: z.string().min(1, 'Description is required'),
      })
    )
    .min(1, 'Add at least one product to compare against'),
});

type FormValues = z.infer<typeof schema>;

interface SimilarityDetectionFormProps {
  submitLabel: string;
  existingProductsLabel: string;
}

export default function SimilarityDetectionForm({
  submitLabel,
  existingProductsLabel,
}: SimilarityDetectionFormProps) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SimilarityDetectionResponse | null>(null);

  const {
    register,
    control,
    handleSubmit,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      product_name: '',
      product_description: '',
      existing_products: [{ name: '', description: '' }],
    },
  });

  const { fields, append, remove } = useFieldArray({
    control,
    name: 'existing_products',
  });

  const onSubmit = async (data: FormValues) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const response = await detectSimilarity(data);
      if (!response.success) {
        setError(response.error || 'Analysis returned no results');
        return;
      }
      setResult(response);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Card>
        <CardContent className="pt-6">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <FormField label="Product name" error={errors.product_name?.message}>
              <Input {...register('product_name')} placeholder="e.g. Panado Extra" />
            </FormField>
            <FormField label="Product description" error={errors.product_description?.message}>
              <Textarea
                {...register('product_description')}
                placeholder="Active ingredient, dosage, indication…"
              />
            </FormField>

            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm font-medium text-foreground">{existingProductsLabel}</span>
                <Button type="button" variant="ghost" size="sm" onClick={() => append({ name: '', description: '' })}>
                  <Plus className="w-4 h-4 mr-1" />
                  Add product
                </Button>
              </div>
              {errors.existing_products?.message && (
                <p className="text-sm text-destructive mb-2">{errors.existing_products.message}</p>
              )}
              <div className="space-y-3">
                {fields.map((field, index) => (
                  <Card key={field.id} className="bg-secondary/30">
                    <CardHeader className="py-3 px-4 flex flex-row items-center justify-between space-y-0">
                      <CardTitle className="text-xs font-medium text-muted-foreground">
                        Product {index + 1}
                      </CardTitle>
                      {fields.length > 1 && (
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          className="h-8 text-destructive hover:text-destructive"
                          onClick={() => remove(index)}
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      )}
                    </CardHeader>
                    <CardContent className="px-4 pb-4 pt-0 space-y-3">
                      <FormField label="Name" error={errors.existing_products?.[index]?.name?.message}>
                        <Input {...register(`existing_products.${index}.name`)} placeholder="Existing product name" />
                      </FormField>
                      <FormField label="Description" error={errors.existing_products?.[index]?.description?.message}>
                        <Textarea
                          {...register(`existing_products.${index}.description`)}
                          placeholder="Brief description"
                          className="min-h-[72px]"
                        />
                      </FormField>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            <Button type="submit" variant="primary" disabled={loading} className="w-full sm:w-auto">
              {loading ? 'Analyzing…' : submitLabel}
            </Button>
          </form>
        </CardContent>
      </Card>

      <AnalysisResult loading={loading} error={error}>
        {result && (
          <>
            {result.risk_level && (
              <div className="mb-4">
                <RiskBadge level={result.risk_level} />
              </div>
            )}
            {result.similar_products && result.similar_products.length > 0 ? (
              <div className="mb-4 overflow-x-auto rounded-lg border border-border">
                <table className="w-full text-sm text-left">
                  <thead>
                    <tr className="border-b border-border bg-secondary/50">
                      <th className="py-2.5 px-4 font-medium">Name</th>
                      <th className="py-2.5 px-4 font-medium">Score</th>
                      <th className="py-2.5 px-4 font-medium">Risk</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.similar_products.map((p, i) => (
                      <tr key={i} className="border-b border-border/80 last:border-0">
                        <td className="py-2.5 px-4">{p.name}</td>
                        <td className="py-2.5 px-4 text-primary">{p.similarity_score}%</td>
                        <td className="py-2.5 px-4 capitalize">{p.risk_level}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="text-sm text-muted-foreground mb-4">No significant similarity detected.</p>
            )}
            {result.recommendations && <ResultList title="Recommendations" items={result.recommendations} />}
          </>
        )}
      </AnalysisResult>
    </>
  );
}

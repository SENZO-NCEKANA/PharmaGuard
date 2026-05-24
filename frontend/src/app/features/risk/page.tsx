'use client';

import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { BarChart3 } from 'lucide-react';
import FeatureLayout from '@/components/layout/FeatureLayout';
import { FormField, Input, Textarea } from '@/components/forms/FormField';
import AnalysisResult, { ConfidenceBar, ResultText } from '@/components/ui/AnalysisResult';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { classifyProduct, getApiErrorMessage } from '@/lib/api';
import type { ClassificationResponse } from '@/lib/analysis-types';

const schema = z.object({
  product_name: z.string().min(1, 'Product name is required'),
  product_description: z.string().min(1, 'Description is required'),
});

type FormValues = z.infer<typeof schema>;

export default function RiskAssessmentPage() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ClassificationResponse | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { product_name: '', product_description: '' },
  });

  const onSubmit = async (data: FormValues) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const response = await classifyProduct(data);
      if (!response.success) {
        setError(response.error || 'Classification failed');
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
    <FeatureLayout
      title="Risk Assessment"
      description="Classify a pharmaceutical product to support regulatory compliance and risk-based decision making."
      icon={BarChart3}
    >
      <Card>
        <CardContent className="pt-6">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <FormField label="Product name" error={errors.product_name?.message}>
              <Input {...register('product_name')} placeholder="e.g. Amoxicillin 500mg" />
            </FormField>
            <FormField label="Product description" error={errors.product_description?.message}>
              <Textarea
                {...register('product_description')}
                placeholder="Formulation, indication, regulatory notes…"
              />
            </FormField>
            <Button type="submit" variant="primary" disabled={loading} className="w-full sm:w-auto">
              {loading ? 'Assessing…' : 'Assess risk'}
            </Button>
          </form>
        </CardContent>
      </Card>

      <AnalysisResult loading={loading} error={error}>
        {result && (
          <div className="grid gap-4 sm:grid-cols-2">
            {result.confidence != null && (
              <div className="sm:col-span-2">
                <ConfidenceBar value={result.confidence} />
              </div>
            )}
            {result.category && <ResultText label="Category" text={result.category} />}
            {result.regulatory_class && (
              <ResultText label="Regulatory class" text={result.regulatory_class} />
            )}
            {result.therapeutic_area && (
              <ResultText label="Therapeutic area" text={result.therapeutic_area} />
            )}
            {result.subcategory && <ResultText label="Subcategory" text={result.subcategory} />}
          </div>
        )}
      </AnalysisResult>
    </FeatureLayout>
  );
}

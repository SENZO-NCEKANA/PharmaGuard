'use client';

import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useDropzone } from 'react-dropzone';
import { Copy, ImagePlus, Package, X } from 'lucide-react';
import FeatureLayout from '@/components/layout/FeatureLayout';
import { FormField, Input, Textarea } from '@/components/forms/FormField';
import AnalysisResult, { ResultList, ResultText } from '@/components/ui/AnalysisResult';
import ComplianceChecklist from '@/components/ui/ComplianceChecklist';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { comparePackagingImages, compareProducts, getApiErrorMessage } from '@/lib/api';
import type { ComparePackagingResponse, ComparisonResponse, PackagingOcrResult } from '@/lib/analysis-types';
import { cn } from '@/lib/utils';

const maxSizeMb = Number(process.env.NEXT_PUBLIC_MAX_FILE_SIZE_MB) || 10;
const maxSizeBytes = maxSizeMb * 1024 * 1024;

const textSchema = z.object({
  product1_name: z.string().min(1, 'Product 1 name is required'),
  product1_description: z.string().min(1, 'Product 1 packaging description is required'),
  product2_name: z.string().min(1, 'Product 2 name is required'),
  product2_description: z.string().min(1, 'Product 2 packaging description is required'),
});

type FormValues = z.infer<typeof textSchema>;
type CompareResult = ComparisonResponse | ComparePackagingResponse;

function isPackagingResponse(r: CompareResult): r is ComparePackagingResponse {
  return 'product1_ocr' in r;
}

function ImageSlot({
  label,
  file,
  preview,
  onDrop,
  onClear,
}: {
  label: string;
  file: File | null;
  preview: string | null;
  onDrop: (files: File[]) => void;
  onClear: () => void;
}) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpeg', '.jpg', '.png'] },
    maxFiles: 1,
    maxSize: maxSizeBytes,
    multiple: false,
  });

  return (
    <div>
      <p className="text-sm font-medium text-foreground mb-2">{label}</p>
      <div
        {...getRootProps()}
        className={cn(
          'border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all',
          isDragActive
            ? 'border-primary bg-primary/5'
            : 'border-border bg-secondary/30 hover:border-primary/50 hover:bg-secondary/50'
        )}
      >
        <input {...getInputProps()} />
        {preview ? (
          <div className="space-y-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={preview} alt={`${label} preview`} className="mx-auto max-h-36 rounded-lg object-contain" />
            <p className="text-xs text-muted-foreground truncate">{file?.name}</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2 py-4">
            <div className="w-10 h-10 rounded-lg bg-primary/10 border border-primary/20 flex items-center justify-center">
              <ImagePlus className="w-5 h-5 text-primary" />
            </div>
            <p className="text-sm text-muted-foreground">
              {isDragActive ? 'Drop image here…' : 'Drag & drop or click to upload'}
            </p>
          </div>
        )}
      </div>
      {file && (
        <Button type="button" variant="ghost" size="sm" className="mt-2 text-destructive" onClick={onClear}>
          <X className="w-4 h-4 mr-1" />
          Remove
        </Button>
      )}
    </div>
  );
}

function OcrPanel({ label, ocr }: { label: string; ocr?: PackagingOcrResult | null }) {
  const [copied, setCopied] = useState(false);
  if (!ocr?.raw_text) return null;

  const copy = async () => {
    await navigator.clipboard.writeText(ocr.raw_text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <Card className="mb-4 bg-secondary/20">
      <CardContent className="pt-4">
        <div className="flex items-center justify-between mb-2">
          <h4 className="text-sm font-semibold text-foreground">{label}</h4>
          <Button type="button" variant="ghost" size="sm" onClick={copy}>
            <Copy className="w-4 h-4 mr-1" />
            {copied ? 'Copied' : 'Copy'}
          </Button>
        </div>
        <pre className="text-xs text-muted-foreground whitespace-pre-wrap font-mono leading-relaxed p-3 rounded-lg bg-background border border-border">
          {ocr.raw_text}
        </pre>
      </CardContent>
    </Card>
  );
}

export default function PackagingAnalysisPage() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<CompareResult | null>(null);
  const [imageA, setImageA] = useState<File | null>(null);
  const [imageB, setImageB] = useState<File | null>(null);
  const [previewA, setPreviewA] = useState<string | null>(null);
  const [previewB, setPreviewB] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    getValues,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(textSchema),
    defaultValues: {
      product1_name: '',
      product1_description: '',
      product2_name: '',
      product2_description: '',
    },
  });

  useEffect(() => {
    if (!imageA) {
      setPreviewA(null);
      return;
    }
    const url = URL.createObjectURL(imageA);
    setPreviewA(url);
    return () => URL.revokeObjectURL(url);
  }, [imageA]);

  useEffect(() => {
    if (!imageB) {
      setPreviewB(null);
      return;
    }
    const url = URL.createObjectURL(imageB);
    setPreviewB(url);
    return () => URL.revokeObjectURL(url);
  }, [imageB]);

  const onSubmit = async (data: FormValues) => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      if (imageA && imageB) {
        const formData = new FormData();
        formData.append('image1', imageA);
        formData.append('image2', imageB);
        formData.append('product1_name', data.product1_name || 'Product A');
        formData.append('product2_name', data.product2_name || 'Product B');
        if (data.product1_description.trim()) formData.append('product1_description', data.product1_description);
        if (data.product2_description.trim()) formData.append('product2_description', data.product2_description);

        const response = await comparePackagingImages(formData);
        if (!response.success) {
          setError(response.error || 'Packaging comparison failed');
          if (response.product1_ocr && !getValues('product1_description')) {
            setValue('product1_description', response.product1_ocr.raw_text);
          }
          if (response.product2_ocr && !getValues('product2_description')) {
            setValue('product2_description', response.product2_ocr.raw_text);
          }
          setResult(response);
          return;
        }
        if (!getValues('product1_description') && response.product1_ocr) {
          setValue('product1_description', response.product1_ocr.raw_text);
        }
        if (!getValues('product2_description') && response.product2_ocr) {
          setValue('product2_description', response.product2_ocr.raw_text);
        }
        setResult(response);
        return;
      }

      if (imageA || imageB) {
        setError('Upload both packaging images, or remove images and fill in both descriptions.');
        return;
      }

      const response = await compareProducts(data);
      if (!response.success) {
        setError(response.error || 'Comparison failed');
        return;
      }
      setResult(response);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const onFormSubmit = handleSubmit(onSubmit, () => {
    if (imageA && imageB) void onSubmit(getValues());
  });

  const handleImageOnlySubmit = () => {
    if (!imageA || !imageB) {
      setError('Upload both packaging images, or fill in all text fields to compare without images.');
      return;
    }
    void onSubmit({
      product1_name: getValues('product1_name') || 'Product A',
      product2_name: getValues('product2_name') || 'Product B',
      product1_description: getValues('product1_description') || '',
      product2_description: getValues('product2_description') || '',
    });
  };

  const packagingResult = result && isPackagingResponse(result) ? result : null;

  return (
    <FeatureLayout
      title="Packaging Analysis"
      description="Upload two packaging images for OCR text extraction and similarity comparison. You can also compare using text descriptions only."
      icon={Package}
    >
      <Card>
        <CardContent className="pt-6">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (imageA && imageB) handleImageOnlySubmit();
              else onFormSubmit(e);
            }}
            className="space-y-6"
          >
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <ImageSlot
                label="Product A — packaging image"
                file={imageA}
                preview={previewA}
                onDrop={(files) => setImageA(files[0] ?? null)}
                onClear={() => setImageA(null)}
              />
              <ImageSlot
                label="Product B — packaging image"
                file={imageB}
                preview={previewB}
                onDrop={(files) => setImageB(files[0] ?? null)}
                onClear={() => setImageB(null)}
              />
            </div>
            <p className="text-xs text-muted-foreground">
              JPEG or PNG, max {maxSizeMb} MB each. With two images, descriptions are optional (filled from OCR).
            </p>

            <div className="grid sm:grid-cols-2 gap-6">
              <div className="space-y-4">
                <h3 className="text-sm font-semibold text-foreground">Product A</h3>
                <FormField label="Name" error={errors.product1_name?.message}>
                  <Input {...register('product1_name')} placeholder="Product A" />
                </FormField>
                <FormField
                  label="Packaging description"
                  error={errors.product1_description?.message}
                  hint="Optional when image A is uploaded"
                >
                  <Textarea {...register('product1_description')} />
                </FormField>
              </div>
              <div className="space-y-4">
                <h3 className="text-sm font-semibold text-foreground">Product B</h3>
                <FormField label="Name" error={errors.product2_name?.message}>
                  <Input {...register('product2_name')} placeholder="Product B" />
                </FormField>
                <FormField
                  label="Packaging description"
                  error={errors.product2_description?.message}
                  hint="Optional when image B is uploaded"
                >
                  <Textarea {...register('product2_description')} />
                </FormField>
              </div>
            </div>

            {error && !loading && <p className="text-sm text-destructive">{error}</p>}

            <Button type="submit" variant="primary" disabled={loading} className="w-full sm:w-auto">
              {loading ? 'Analyzing…' : 'Compare packaging'}
            </Button>
          </form>
        </CardContent>
      </Card>

      <AnalysisResult loading={loading} error={loading ? null : error}>
        {packagingResult && (
          <>
            <OcrPanel label="Product A — extracted text" ocr={packagingResult.product1_ocr} />
            <OcrPanel label="Product B — extracted text" ocr={packagingResult.product2_ocr} />
            {(packagingResult.product1_compliance || packagingResult.product2_compliance) && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                {packagingResult.product1_compliance && (
                  <ComplianceChecklist
                    title="Product A — label compliance"
                    compliance={packagingResult.product1_compliance}
                  />
                )}
                {packagingResult.product2_compliance && (
                  <ComplianceChecklist
                    title="Product B — label compliance"
                    compliance={packagingResult.product2_compliance}
                  />
                )}
              </div>
            )}
          </>
        )}
        {result?.success && result.comparison && <ResultText label="Comparison" text={result.comparison} />}
        {result?.success && result.risk_assessment && (
          <ResultText label="Risk assessment" text={result.risk_assessment} />
        )}
        {result?.success && result.similarities && (
          <ResultList title="Similarities" items={result.similarities} />
        )}
        {result?.success && result.differences && (
          <ResultList title="Differences" items={result.differences} />
        )}
      </AnalysisResult>
    </FeatureLayout>
  );
}

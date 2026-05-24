import { FileSearch } from 'lucide-react';
import FeatureLayout from '@/components/layout/FeatureLayout';
import SimilarityDetectionForm from '@/components/forms/SimilarityDetectionForm';

export default function NameAnalysisPage() {
  return (
    <FeatureLayout
      title="Name Analysis"
      description="Detect phonetic and semantic similarity between a proposed pharmaceutical name and products already on the market."
      icon={FileSearch}
    >
      <SimilarityDetectionForm
        submitLabel="Analyze name similarity"
        existingProductsLabel="Existing products in registry"
      />
    </FeatureLayout>
  );
}

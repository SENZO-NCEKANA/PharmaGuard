import { Eye } from 'lucide-react';
import FeatureLayout from '@/components/layout/FeatureLayout';
import SimilarityDetectionForm from '@/components/forms/SimilarityDetectionForm';

export default function SurveillancePage() {
  return (
    <FeatureLayout
      title="Post-Market Surveillance"
      description="Check one product against a list of others for names that are easy to confuse."
      icon={Eye}
    >
      <SimilarityDetectionForm
        submitLabel="Run surveillance check"
        existingProductsLabel="Products in surveillance registry"
      />
    </FeatureLayout>
  );
}

import { Eye } from 'lucide-react';
import FeatureLayout from '@/components/layout/FeatureLayout';
import SimilarityDetectionForm from '@/components/forms/SimilarityDetectionForm';

export default function SurveillancePage() {
  return (
    <FeatureLayout
      title="Post-Market Surveillance"
      description="Monitor a product against your catalog to flag naming conflicts and potential counterfeit risks in real time."
      icon={Eye}
    >
      <SimilarityDetectionForm
        submitLabel="Run surveillance check"
        existingProductsLabel="Products in surveillance registry"
      />
    </FeatureLayout>
  );
}

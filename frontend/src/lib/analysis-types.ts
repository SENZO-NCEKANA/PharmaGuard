export interface TextAnalysisRequest {
  text: string;
  analysis_type?: string;
}

export interface EntityExtractionRequest {
  text: string;
}

export interface ProductComparisonRequest {
  product1_name: string;
  product1_description: string;
  product2_name: string;
  product2_description: string;
}

export interface ProductClassificationRequest {
  product_name: string;
  product_description: string;
}

export interface SimilarityDetectionRequest {
  product_name: string;
  product_description: string;
  existing_products: Array<{ name: string; description: string }>;
}

export interface AnalysisResponse {
  success: boolean;
  analysis?: string | null;
  key_findings?: string[] | null;
  recommendations?: string[] | null;
  error?: string | null;
}

export interface EntityExtractionResponse {
  success: boolean;
  entities?: Record<string, string[]> | null;
  error?: string | null;
}

export interface ComparisonResponse {
  success: boolean;
  comparison?: string | null;
  similarities?: string[] | null;
  differences?: string[] | null;
  risk_assessment?: string | null;
  error?: string | null;
}

export interface ClassificationResponse {
  success: boolean;
  category?: string | null;
  subcategory?: string | null;
  therapeutic_area?: string | null;
  regulatory_class?: string | null;
  confidence?: number | null;
  error?: string | null;
}

export interface SimilarProduct {
  name: string;
  similarity_score: number;
  risk_level: string;
  concerns?: string[];
}

export interface SimilarityDetectionResponse {
  success: boolean;
  similar_products?: SimilarProduct[] | null;
  risk_level?: string | null;
  recommendations?: string[] | null;
  error?: string | null;
}

export interface PackagingOcrResult {
  raw_text: string;
  lines: string[];
}

export type ComplianceStatus = 'found' | 'missing';

export interface ComplianceItem {
  id: string;
  label: string;
  status: ComplianceStatus;
}

export interface ComplianceSummary {
  found: number;
  missing: number;
  total: number;
}

export interface LabelComplianceResult {
  required_labeling: ComplianceItem[];
  safety_warnings?: ComplianceItem[] | null;
  summary: ComplianceSummary;
}

export interface ComparePackagingResponse {
  success: boolean;
  product1_ocr?: PackagingOcrResult | null;
  product2_ocr?: PackagingOcrResult | null;
  product1_compliance?: LabelComplianceResult | null;
  product2_compliance?: LabelComplianceResult | null;
  comparison?: string | null;
  similarities?: string[] | null;
  differences?: string[] | null;
  risk_assessment?: string | null;
  error?: string | null;
}

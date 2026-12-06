import axios, { AxiosError } from 'axios';
import type { AgentChatResponse, AgentStatusResponse, ChatMessage } from './agent-types';
import type {
  ComparePackagingResponse,
  ComparisonResponse,
  ClassificationResponse,
  ProductClassificationRequest,
  ProductComparisonRequest,
  SimilarityDetectionRequest,
  SimilarityDetectionResponse,
} from './analysis-types';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: Number(process.env.NEXT_PUBLIC_API_TIMEOUT) || 30000,
  headers: { 'Content-Type': 'application/json' },
});

export function getApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ detail?: string }>;
    if (axiosError.code === 'ERR_NETWORK' || !axiosError.response) {
      return 'Cannot reach API — is the server running on port 8000?';
    }
    const detail: unknown = axiosError.response?.data?.detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) return detail.map((d) => String(d)).join(', ');
    return axiosError.message;
  }
  if (error instanceof Error) return error.message;
  return 'An unexpected error occurred';
}

// ---------------------------------------------------------------------------
// Async task helpers
// ---------------------------------------------------------------------------

interface TaskSubmittedResponse {
  task_id: string;
  status: string;
  message: string;
}

interface TaskStatusResponse<T = unknown> {
  task_id: string;
  status: string;
  result?: T | null;
  error?: string | null;
}

async function pollTask<T>(
  taskId: string,
  intervalMs = 1500,
  timeoutMs = 120_000
): Promise<T> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    await new Promise((r) => setTimeout(r, intervalMs));
    const { data } = await api.get<TaskStatusResponse<T>>(
      `/analysis/tasks/${taskId}`
    );
    if (data.status === 'SUCCESS') {
      if (!data.result) throw new Error('Task succeeded but returned no result');
      return data.result;
    }
    if (data.status === 'FAILURE') {
      throw new Error(data.error ?? 'Task failed');
    }
  }
  throw new Error('Analysis timed out — please try again');
}

// ---------------------------------------------------------------------------
// Public API functions — same signatures as before
// ---------------------------------------------------------------------------

export async function detectSimilarity(
  request: SimilarityDetectionRequest
): Promise<SimilarityDetectionResponse> {
  const { data } = await api.post<TaskSubmittedResponse>(
    '/analysis/detect-similarity',
    request
  );
  return pollTask<SimilarityDetectionResponse>(data.task_id);
}

export async function compareProducts(
  request: ProductComparisonRequest
): Promise<ComparisonResponse> {
  const { data } = await api.post<TaskSubmittedResponse>(
    '/analysis/compare-products',
    request
  );
  return pollTask<ComparisonResponse>(data.task_id);
}

export async function classifyProduct(
  request: ProductClassificationRequest
): Promise<ClassificationResponse> {
  const { data } = await api.post<TaskSubmittedResponse>(
    '/analysis/classify-product',
    request
  );
  return pollTask<ClassificationResponse>(data.task_id);
}

export async function comparePackagingImages(
  formData: FormData
): Promise<ComparePackagingResponse> {
  const { data } = await api.post<TaskSubmittedResponse>(
    '/analysis/compare-packaging',
    formData,
    { headers: { 'Content-Type': 'multipart/form-data' } }
  );
  return pollTask<ComparePackagingResponse>(data.task_id, 2000, 180_000);
}

export async function getAgentStatus(): Promise<AgentStatusResponse> {
  const { data } = await api.get<AgentStatusResponse>('/agent/status');
  return data;
}

export async function sendAgentMessage(messages: ChatMessage[]): Promise<AgentChatResponse> {
  const { data } = await api.post<AgentChatResponse>('/agent/chat', { messages }, { timeout: 90000 });
  return data;
}

export async function checkAnalysisHealth(): Promise<boolean> {
  try {
    const { data } = await api.get<{ status: string }>('/analysis/health');
    return data.status === 'healthy';
  } catch {
    return false;
  }
}

// ---------------------------------------------------------------------------
// Dashboard — Products
// ---------------------------------------------------------------------------

export interface Product {
  id: string;
  product_name: string;
  active_ingredient: string;
  strength?: string;
  manufacturer?: string;
  risk_level?: string;
}

// Same fields as ProductListResponse in backend/app/schemas/product.py
export interface ProductsResponse {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface ProductSearchResult {
  product: Product;
  score: number | null; // null until the search index has been built
  index_size?: number;
}

export interface ProductSearchResponse {
  results: ProductSearchResult[];
  query: string;
  index_size: number;
}

export async function getProducts(skip = 0, limit = 20): Promise<ProductsResponse> {
  const { data } = await api.get<ProductsResponse>('/products/', { params: { skip, limit } });
  return data;
}

export async function searchProducts(q: string): Promise<ProductSearchResponse> {
  const { data } = await api.get<ProductSearchResponse>('/products/search', { params: { q } });
  return data;
}

export async function createProduct(product: Omit<Product, 'id'>): Promise<Product> {
  const { data } = await api.post<Product>('/products/', product);
  return data;
}

// ---------------------------------------------------------------------------
// Dashboard — Monitoring
// ---------------------------------------------------------------------------

export interface ScheduledJob {
  task: string;
  cron: string;
  description: string;
}

export interface TriggerResponse {
  task_id: string;
  task_name: string;
  status: string;
}

export interface DigestReport {
  id: string;
  report_type: string;
  created_at: string;
  success: boolean;
  result: Record<string, unknown>;
}

export async function getSchedule(): Promise<ScheduledJob[]> {
  const { data } = await api.get<{ timezone: string; jobs: ScheduledJob[] }>('/monitoring/schedule');
  return data.jobs ?? [];
}

export async function triggerTask(taskName: string): Promise<TriggerResponse> {
  const { data } = await api.post<TriggerResponse>(`/monitoring/trigger/${taskName}`);
  return data;
}

export async function getDigest(limit = 20): Promise<DigestReport[]> {
  const { data } = await api.get<{ count: number; reports: DigestReport[] }>(
    '/monitoring/digest',
    { params: { limit } }
  );
  return data.reports ?? [];
}

// ---------------------------------------------------------------------------
// Dashboard — Agent Workflows
// ---------------------------------------------------------------------------

export interface WorkflowRequest {
  query: string;
  image_base64?: string;
  image_content_type?: string;
}

export interface AgentStep {
  tool: string;
  input: Record<string, unknown>;
  output: string;
}

export interface WorkflowResponse {
  answer?: string;
  final_report?: string;
  risk_level?: string;
  summary?: string;
  steps?: AgentStep[];
  agent_results?: Record<string, unknown>;
  orchestration_steps?: string[];
  total_agent_calls?: number;
}

export async function runWorkflow(req: WorkflowRequest): Promise<WorkflowResponse> {
  const { data } = await api.post<WorkflowResponse>('/agent/workflow', req, { timeout: 120_000 });
  return data;
}

export async function runMultiWorkflow(req: WorkflowRequest): Promise<WorkflowResponse> {
  const { data } = await api.post<WorkflowResponse>('/agent/multi-workflow', req, { timeout: 180_000 });
  return data;
}

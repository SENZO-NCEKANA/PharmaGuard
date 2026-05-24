'use client';

import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Loader2, Upload, X, Zap, Network } from 'lucide-react';
import { runWorkflow, runMultiWorkflow, type WorkflowResponse, type AgentStep } from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { RiskBadge } from '@/components/ui/AnalysisResult';
import AgentSteps from '@/components/dashboard/AgentSteps';

function toBase64(file: File): Promise<string> {
  return new Promise((res, rej) => {
    const reader = new FileReader();
    reader.onload = () => res((reader.result as string).split(',')[1]);
    reader.onerror = rej;
    reader.readAsDataURL(file);
  });
}

function ImageDropzone({
  onFile,
  file,
  onClear,
}: {
  onFile: (f: File) => void;
  file: File | null;
  onClear: () => void;
}) {
  const onDrop = useCallback((accepted: File[]) => { if (accepted[0]) onFile(accepted[0]); }, [onFile]);
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': [] },
    maxFiles: 1,
  });

  if (file) {
    return (
      <div className="flex items-center gap-3 p-3 rounded-lg border border-border bg-secondary/30">
        <Upload className="w-4 h-4 text-muted-foreground shrink-0" />
        <span className="text-sm truncate flex-1">{file.name}</span>
        <button type="button" onClick={onClear} className="text-muted-foreground hover:text-foreground">
          <X className="w-4 h-4" />
        </button>
      </div>
    );
  }

  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
        isDragActive ? 'border-primary bg-primary/5' : 'border-border hover:border-primary/50'
      }`}
    >
      <input {...getInputProps()} />
      <Upload className="w-6 h-6 mx-auto mb-2 text-muted-foreground" />
      <p className="text-sm text-muted-foreground">
        {isDragActive ? 'Drop image here' : 'Drag & drop a packaging image, or click to browse'}
      </p>
    </div>
  );
}

export default function AnalysisPage() {
  const [query, setQuery] = useState('');
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [mode, setMode] = useState<'single' | 'multi' | null>(null);
  const [result, setResult] = useState<WorkflowResponse | null>(null);
  const [error, setError] = useState('');

  async function run(selectedMode: 'single' | 'multi') {
    if (!query.trim()) return;
    setLoading(true);
    setMode(selectedMode);
    setResult(null);
    setError('');
    try {
      let image_base64: string | undefined;
      let image_content_type: string | undefined;
      if (imageFile) {
        image_base64 = await toBase64(imageFile);
        image_content_type = imageFile.type || 'image/jpeg';
      }
      const fn = selectedMode === 'single' ? runWorkflow : runMultiWorkflow;
      const data = await fn({ query, image_base64, image_content_type });
      setResult(data);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Analysis failed');
    } finally {
      setLoading(false);
    }
  }

  const steps: AgentStep[] = result?.steps ?? [];

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-2xl font-semibold">Analysis</h1>
        <p className="text-muted-foreground text-sm mt-1">
          Run single or multi-agent workflows on pharmaceutical label text
        </p>
      </div>

      <Card className="mb-6">
        <CardContent className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Query / Label Text</label>
            <Textarea
              placeholder="Enter product name, label text, or a question to analyze…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              rows={4}
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Packaging Image (optional)</label>
            <ImageDropzone file={imageFile} onFile={setImageFile} onClear={() => setImageFile(null)} />
          </div>

          <div className="flex gap-3">
            <Button
              variant="outline"
              className="flex-1 gap-2"
              onClick={() => run('single')}
              disabled={loading || !query.trim()}
            >
              {loading && mode === 'single' ? <Loader2 className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
              Single Agent
            </Button>
            <Button
              variant="primary"
              className="flex-1 gap-2"
              onClick={() => run('multi')}
              disabled={loading || !query.trim()}
            >
              {loading && mode === 'multi' ? <Loader2 className="w-4 h-4 animate-spin" /> : <Network className="w-4 h-4" />}
              Multi Agent
            </Button>
          </div>
        </CardContent>
      </Card>

      {loading && (
        <Card>
          <CardContent className="py-12 flex flex-col items-center gap-3">
            <Loader2 className="w-8 h-8 text-primary animate-spin" />
            <p className="text-sm text-muted-foreground">
              {mode === 'multi' ? 'Running 4 specialized agents…' : 'Analyzing with AI agent…'}
            </p>
            <div className="w-full max-w-xs h-1.5 rounded-full bg-secondary overflow-hidden">
              <div className="h-full w-1/3 bg-primary rounded-full animate-pulse" />
            </div>
          </CardContent>
        </Card>
      )}

      {error && (
        <Card className="border-destructive/30 bg-destructive/5">
          <CardContent className="p-5 text-sm text-destructive">{error}</CardContent>
        </Card>
      )}

      {result && !loading && (
        <div className="space-y-4">
          {result.risk_level && (
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-base flex items-center gap-3">
                  Risk Assessment
                  <RiskBadge level={result.risk_level} />
                </CardTitle>
              </CardHeader>
              {result.summary && (
                <CardContent>
                  <p className="text-sm text-muted-foreground">{result.summary}</p>
                </CardContent>
              )}
            </Card>
          )}

          {(result.final_report || result.answer) && (
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-base">Report</CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="text-sm text-foreground/90 whitespace-pre-wrap leading-relaxed font-sans">
                  {result.final_report ?? result.answer}
                </pre>
              </CardContent>
            </Card>
          )}

          <AgentSteps
            steps={steps}
            orchestrationSteps={result.orchestration_steps}
          />
        </div>
      )}
    </div>
  );
}

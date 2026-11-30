import type { HealthResponse } from '../types';

export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch('/api/health', { signal: AbortSignal.timeout(5000) });
  if (!response.ok) throw new Error('Không thể kết nối API.');
  return response.json() as Promise<HealthResponse>;
}

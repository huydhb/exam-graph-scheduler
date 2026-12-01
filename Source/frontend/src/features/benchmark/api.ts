import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockBenchmark } from './mockData';
import type { BenchmarkResponse } from './types';

/**
 * F08: chạy hai thuật toán trên bộ dữ liệu hiện hành. Backend đo thời gian tách khỏi animation,
 * lặp 5 lần lấy trung vị. `datasetId` chỉ dùng cho dữ liệu mẫu.
 */
export async function runBenchmark(datasetId: string): Promise<BenchmarkResponse> {
  if (USE_MOCK) return mockBenchmark(datasetId);
  return requestJson<BenchmarkResponse>('/api/benchmark');
}

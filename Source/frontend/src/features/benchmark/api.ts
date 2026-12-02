import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockBenchmark } from './mockData';
import { mockRandomOrders } from './mockRandomOrders';
import type { BenchmarkResponse, RandomOrdersResponse } from './types';

export const MAX_RUNS = 1000;

/** F14: tô tham lam theo `runs` thứ tự đỉnh ngẫu nhiên (1 ≤ runs ≤ 1000), cùng `seed` luôn ra cùng kết quả. */
export async function fetchRandomOrders(datasetId: string, runs: number, seed: number): Promise<RandomOrdersResponse> {
  if (USE_MOCK) return mockRandomOrders(datasetId, runs, seed);
  return requestJson<RandomOrdersResponse>(`/api/random-orders?n=${runs}&seed=${seed}`);
}

/**
 * F08: chạy hai thuật toán trên bộ dữ liệu hiện hành. Backend đo thời gian tách khỏi animation,
 * lặp 5 lần lấy trung vị. `datasetId` chỉ dùng cho dữ liệu mẫu.
 */
export async function runBenchmark(datasetId: string): Promise<BenchmarkResponse> {
  if (USE_MOCK) return mockBenchmark(datasetId);
  return requestJson<BenchmarkResponse>('/api/benchmark');
}

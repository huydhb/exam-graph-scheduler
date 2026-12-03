import { mockBenchmark } from './mockData';
import type { RandomOrdersResponse } from './types';

/** Trọng số số ca theo từng bộ, bắt đầu từ số ca của DSATUR; chỉ là số liệu minh họa. */
const weights: Record<string, number[]> = {
  small: [0.17, 0.82, 0.01],
  medium: [0.1, 0.3, 0.4, 0.2],
  large: [0.05, 0.2, 0.35, 0.3, 0.1],
  counterexample: [0.25, 0.5, 0.25],
};

/** Bộ sinh số ngẫu nhiên có seed (mulberry32): cùng seed luôn cho cùng kết quả. */
function seeded(seed: number): () => number {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Giả lập `GET /api/random-orders`: tô tham lam theo `runs` thứ tự đỉnh ngẫu nhiên. */
export function mockRandomOrders(datasetId: string, runs: number, seed: number): RandomOrdersResponse {
  const benchmark = mockBenchmark(datasetId);
  const dsatur = benchmark.results.find(item => item.algorithm === 'dsatur')?.colors_used ?? 0;
  const welshPowell = benchmark.results.find(item => item.algorithm === 'welsh_powell')?.colors_used ?? 0;
  const list = weights[datasetId] ?? weights.small;
  const random = seeded(seed);
  const histogram: Record<string, number> = {};
  for (let i = 0; i < runs; i++) {
    let pick = random();
    let index = 0;
    while (index < list.length - 1 && pick >= list[index]) { pick -= list[index]; index++; }
    const colors = String(dsatur + index);
    histogram[colors] = (histogram[colors] ?? 0) + 1;
  }
  const keys = Object.keys(histogram).map(Number);
  return { histogram, best: Math.min(...keys), worst: Math.max(...keys), welsh_powell_colors: welshPowell, dsatur_colors: dsatur };
}

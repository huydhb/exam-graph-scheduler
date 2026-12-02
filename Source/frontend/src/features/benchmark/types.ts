export type AlgorithmId = 'dsatur' | 'welsh_powell';

export interface AlgorithmResult {
  algorithm: AlgorithmId;
  colors_used: number;
  execution_time_ms: number;
  peak_rooms: number;
  total_allocations: number;
  heavy_students: number;
  is_valid: boolean;
}

/** Khớp `GET /api/benchmark` (F08). */
export interface BenchmarkResponse {
  dataset: { id: string; vertices: number; students: number; edges: number; density: number };
  /** Có thể `null` khi backend chưa tính được cận dưới. */
  lower_bound: number | null;
  results: AlgorithmResult[];
}

/** Khớp `GET /api/random-orders` (F14). `histogram` ánh xạ số ca → số lượt. */
export interface RandomOrdersResponse {
  histogram: Record<string, number>;
  best: number;
  worst: number;
  welsh_powell_colors: number;
  dsatur_colors: number;
}

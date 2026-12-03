import type { BenchmarkResponse } from './types';

interface Preset {
  vertices: number; students: number; edges: number; lower_bound: number;
  dsatur: { colors: number; ms: number; allocations: number }; welshPowell: { colors: number; ms: number };
}

/** Số liệu minh họa theo từng bộ cho tới khi `GET /api/benchmark` sẵn sàng; không dùng cho báo cáo. */
const presets: Record<string, Preset> = {
  small: { vertices: 10, students: 312, edges: 18, lower_bound: 3, dsatur: { colors: 3, ms: 0.09, allocations: 11 }, welshPowell: { colors: 4, ms: 0.05 } },
  medium: { vertices: 40, students: 800, edges: 220, lower_bound: 6, dsatur: { colors: 7, ms: 0.9, allocations: 52 }, welshPowell: { colors: 9, ms: 0.5 } },
  large: { vertices: 150, students: 3000, edges: 2400, lower_bound: 12, dsatur: { colors: 14, ms: 12.4, allocations: 210 }, welshPowell: { colors: 17, ms: 8.1 } },
  counterexample: { vertices: 8, students: 80, edges: 12, lower_bound: 2, dsatur: { colors: 2, ms: 0.06, allocations: 8 }, welshPowell: { colors: 4, ms: 0.04 } },
};

export function mockBenchmark(datasetId: string): BenchmarkResponse {
  const preset = presets[datasetId] ?? presets.small;
  const density = preset.edges / ((preset.vertices * (preset.vertices - 1)) / 2);
  const common = { peak_rooms: 4, total_allocations: preset.dsatur.allocations, heavy_students: 0, is_valid: true };
  return {
    dataset: { id: datasetId, vertices: preset.vertices, students: preset.students, edges: preset.edges, density },
    lower_bound: preset.lower_bound,
    results: [
      { algorithm: 'dsatur', colors_used: preset.dsatur.colors, execution_time_ms: preset.dsatur.ms, ...common },
      { algorithm: 'welsh_powell', colors_used: preset.welshPowell.colors, execution_time_ms: preset.welshPowell.ms, ...common },
    ],
  };
}

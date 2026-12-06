import { canonicalEdgeId } from './graphHelpers';
import type { CliqueAnalysis, ConflictEdge, LowerBound } from './types';

// Dữ liệu cận dưới clique mẫu khớp 1-1 với đồ thị trong `mockData.ts`, `sampleRun.ts`
// và số ca từ `features/simulation/mockRunSteps.json` (chỉ dùng khi `USE_MOCK = true`).
const MOCK_LOWER_BOUNDS: Record<string, LowerBound> = {
  f04_example: {
    clique: ['A', 'B', 'C'],
    lower_bound: 3,
    is_exact: true,
    welsh_powell_colors: 3,
    dsatur_colors: 3,
    welsh_powell_optimal: true,
    dsatur_optimal: true,
    explanation:
      'Cần ít nhất 3 ca vì 3 môn A, B, C đôi một trùng sinh viên. Cả DSATUR và Welsh–Powell đều dùng 3 ca nên đã tối ưu.',
  },
  small: {
    clique: ['M01', 'M02', 'M04'],
    lower_bound: 3,
    is_exact: true,
    welsh_powell_colors: 3,
    dsatur_colors: 3,
    welsh_powell_optimal: true,
    dsatur_optimal: true,
    explanation:
      'Cần ít nhất 3 ca vì 3 môn M01, M02, M04 đôi một trùng sinh viên. Cả DSATUR và Welsh–Powell đều dùng 3 ca nên đã tối ưu.',
  },
  counterexample: {
    clique: ['A1', 'B2'],
    lower_bound: 2,
    is_exact: true,
    welsh_powell_colors: 4,
    dsatur_colors: 2,
    welsh_powell_optimal: false,
    dsatur_optimal: true,
    explanation:
      'Cần ít nhất 2 ca vì 2 môn A1 và B2 có sinh viên học chung. DSATUR dùng 2 ca nên đã tối ưu; Welsh–Powell dùng 4 ca nên chưa chứng minh được tối ưu.',
  },
  medium: {
    clique: ['V26', 'V29', 'V31', 'V34', 'V35', 'V37', 'V39'],
    lower_bound: 7,
    is_exact: true,
    welsh_powell_colors: 7,
    dsatur_colors: 7,
    welsh_powell_optimal: true,
    dsatur_optimal: true,
    explanation:
      'Cần ít nhất 7 ca vì 7 môn này đôi một trùng sinh viên (21 cặp xung đột). Cả DSATUR và Welsh–Powell đều dùng 7 ca nên đã tối ưu.',
  },
  large: {
    clique: ['S115', 'S117', 'S118', 'S121', 'S124', 'S133', 'S136'],
    lower_bound: 7,
    is_exact: true,
    welsh_powell_colors: 15,
    dsatur_colors: 14,
    welsh_powell_optimal: false,
    dsatur_optimal: false,
    explanation:
      'Cần ít nhất 7 ca vì 7 môn này đôi một trùng sinh viên (21 cặp xung đột). DSATUR dùng 14 ca và Welsh–Powell dùng 15 ca — đều lớn hơn cận dưới 7 nên chưa chứng minh được tối ưu.',
  },
};

/**
 * Kiểm chứng tập đỉnh `clique` có thật sự đôi một kề nhau trên `edges` (đủ k*(k-1)/2 cạnh)
 * và trả về danh sách mã cạnh thuộc clique.
 */
export function analyzeClique(
  clique: readonly string[],
  edges: readonly ConflictEdge[],
): CliqueAnalysis {
  const uniqueIds = [...new Set(clique)];
  const cliqueSet = new Set(uniqueIds);
  const k = uniqueIds.length;
  const expectedPairs = (k * (k - 1)) / 2;

  const matched = new Set<string>();
  for (const edge of edges) {
    if (edge.source === edge.target) continue;
    if (cliqueSet.has(edge.source) && cliqueSet.has(edge.target)) {
      matched.add(canonicalEdgeId(edge.source, edge.target));
    }
  }

  return {
    expectedPairs,
    edgeIds: [...matched],
    isPairwiseAdjacent: matched.size === expectedPairs,
  };
}

/** Trả dữ liệu cận dưới mẫu theo `datasetId` khi chưa kết nối API thật. */
export function mockLowerBound(datasetId: string): LowerBound {
  const entry = MOCK_LOWER_BOUNDS[datasetId] ?? MOCK_LOWER_BOUNDS.small;
  return { ...entry, clique: [...entry.clique] };
}

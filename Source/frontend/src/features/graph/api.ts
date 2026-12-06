import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockGraphDataset } from './mockData';
import { mockLowerBound } from './mockLowerBound';
import type { GraphResponse, LowerBound } from './types';

/** Lấy đồ thị xung đột (F02, F03) theo bộ dữ liệu hiện hành hoặc `datasetId` chỉ định. */
export async function fetchGraph(datasetId: string): Promise<GraphResponse> {
  if (USE_MOCK) return mockGraphDataset(datasetId);
  return requestJson<GraphResponse>(`/api/graph?dataset_id=${encodeURIComponent(datasetId)}`);
}

/** Lấy cận dưới số ca bằng clique lớn nhất (F13) theo bộ dữ liệu hiện hành hoặc `datasetId`. */
export async function fetchLowerBound(datasetId: string): Promise<LowerBound> {
  if (USE_MOCK) return mockLowerBound(datasetId);
  return requestJson<LowerBound>(`/api/lower-bound?dataset_id=${encodeURIComponent(datasetId)}`);
}

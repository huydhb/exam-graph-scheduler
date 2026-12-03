import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockGraphDataset } from './mockData';
import type { GraphResponse } from './types';

/** Lấy đồ thị xung đột (F02, F03) theo bộ dữ liệu hiện hành hoặc `datasetId` chỉ định. */
export async function fetchGraph(datasetId: string): Promise<GraphResponse> {
  if (USE_MOCK) return mockGraphDataset(datasetId);
  return requestJson<GraphResponse>(`/api/graph?dataset_id=${encodeURIComponent(datasetId)}`);
}

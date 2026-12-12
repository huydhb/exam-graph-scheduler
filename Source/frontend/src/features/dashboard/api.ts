import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockOverview } from './mockData';
import type { AlgorithmName, Overview } from './types';

interface GraphResponse {
  nodes: { id: string; color_id: number | null }[];
  edges: { source: string; target: string }[];
  metrics: { vertices: number; edges: number };
  components: string[][];
  algorithm?: AlgorithmName | null;
}

/** Số liệu tổng quan của bộ dữ liệu hiện hành, lấy từ `GET /api/graph`. */
export async function fetchOverview(datasetId: string): Promise<Overview> {
  if (USE_MOCK) return mockOverview(datasetId);
  const graph = await requestJson<GraphResponse>('/api/graph');
  const colors = new Set(graph.nodes.map(node => node.color_id).filter((color): color is number => color !== null));
  return {
    subjects: graph.metrics.vertices,
    edges: graph.metrics.edges,
    components: graph.components.length,
    colors_used: colors.size > 0 ? colors.size : null,
    algorithm: graph.algorithm ?? null,
    nodes: graph.nodes,
    edge_list: graph.edges,
  };
}

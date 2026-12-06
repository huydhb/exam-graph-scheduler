import { sampleDsaturRun } from '../../mocks/sampleRun';
import { mockGraphDataset } from '../graph/mockData';
import rawMockRunSteps from './mockRunSteps.json';
import type {
  AlgorithmRun,
  RunMetrics,
  SimulationAlgorithm,
  StepLog,
  SubjectNode,
} from './types';

export const F04_EXAMPLE_DATASET_ID = 'f04_example';

type KnownMockDatasetId = 'small' | 'counterexample' | 'medium' | 'large';

interface StoredRunPayload {
  steps: StepLog[];
  metrics: RunMetrics;
}

const mockRunSteps = rawMockRunSteps as unknown as Record<
  KnownMockDatasetId | typeof F04_EXAMPLE_DATASET_ID,
  Record<SimulationAlgorithm, StoredRunPayload>
>;

function applyFinalColors(nodes: readonly SubjectNode[], steps: readonly StepLog[]): SubjectNode[] {
  const colorByNode = new Map<string, number>();
  for (const step of steps) {
    colorByNode.set(step.active_node, step.assigned_color);
  }
  return nodes.map(node => ({
    ...node,
    color_id: colorByNode.get(node.id) ?? null,
  }));
}

function normalizeDatasetKey(datasetId: string): KnownMockDatasetId {
  if (
    datasetId === 'small' ||
    datasetId === 'counterexample' ||
    datasetId === 'medium' ||
    datasetId === 'large'
  ) {
    return datasetId;
  }
  return 'small';
}

/** Trả nhật ký mô phỏng tĩnh đã xác thực với `dsatur.py` và `welsh_powell.py`. */
export function mockAlgorithmRun(
  algorithm: SimulationAlgorithm,
  datasetId: string,
): AlgorithmRun {
  if (datasetId === F04_EXAMPLE_DATASET_ID) {
    if (algorithm === 'dsatur') return sampleDsaturRun;
    const payload = mockRunSteps[F04_EXAMPLE_DATASET_ID].welsh_powell;
    return {
      run_id: 'mock-f04-welsh-powell',
      algorithm: 'welsh_powell',
      nodes: applyFinalColors(sampleDsaturRun.nodes, payload.steps),
      edges: sampleDsaturRun.edges,
      steps: payload.steps,
      metrics: payload.metrics,
    };
  }

  const key = normalizeDatasetKey(datasetId);
  const graph = mockGraphDataset(key);
  const payload = mockRunSteps[key][algorithm];

  return {
    run_id: `mock-${key}-${algorithm}`,
    algorithm,
    nodes: applyFinalColors(graph.nodes, payload.steps),
    edges: graph.edges,
    steps: payload.steps,
    metrics: payload.metrics,
  };
}

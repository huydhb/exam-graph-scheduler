import type {
  Algorithm,
  AlgorithmRun,
  ConflictEdge,
  RunMetrics,
  RunRequest,
  StepLog,
  SubjectNode,
} from '../../types';

export type {
  Algorithm,
  AlgorithmRun,
  ConflictEdge,
  RunMetrics,
  RunRequest,
  StepLog,
  SubjectNode,
};

export type SimulationAlgorithm = 'dsatur' | 'welsh_powell';

export type PlaybackSpeed = 0.5 | 1 | 2;

export const PLAYBACK_SPEEDS: readonly PlaybackSpeed[] = [0.5, 1, 2];

export const BASE_STEP_DELAY_MS = 1000;

export interface StepNeighborInfo {
  node: SubjectNode;
  weight: number;
  edgeId: string;
  colorId: number | null;
}

export interface SimulationStepState {
  stepIndex: number;
  totalSteps: number;
  nodes: SubjectNode[];
  colorByNode: Record<string, number | null>;
  activeNode: string | null;
  activeSubject: SubjectNode | null;
  currentStep: StepLog | null;
  highlightedEdges: string[];
  activeNeighbors: StepNeighborInfo[];
  coloredCount: number;
  degreeOrderRank: Record<string, number>;
}

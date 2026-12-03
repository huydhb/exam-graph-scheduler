import { canonicalEdgeId, getNeighborEntries } from '../graph/graphHelpers';
import type { AlgorithmRun, SimulationStepState, StepNeighborInfo, SubjectNode } from './types';

/** Tính thứ hạng theo bậc giảm dần (bằng bậc giữ nguyên thứ tự đầu vào) cho Welsh–Powell. */
export function computeDegreeOrderRank(nodes: readonly SubjectNode[]): Record<string, number> {
  const indexed = nodes.map((node, index) => ({ id: node.id, degree: node.degree, index }));
  indexed.sort((a, b) => b.degree - a.degree || a.index - b.index);

  const rank: Record<string, number> = {};
  indexed.forEach((item, pos) => {
    rank[item.id] = pos + 1;
  });
  return rank;
}

/** Kẹp chỉ số bước về đoạn hợp lệ [0, totalSteps]. */
export function clampStepIndex(stepIndex: number, totalSteps: number): number {
  const safeMax = Math.max(0, Math.trunc(totalSteps));
  if (!Number.isFinite(stepIndex)) return 0;
  return Math.min(Math.max(0, Math.trunc(stepIndex)), safeMax);
}

/**
 * Tái tạo trạng thái đồ thị tại bước `i` bằng cách áp dụng tuần tự `steps[0..i-1]`
 * lên tập đỉnh chưa tô màu (`color_id: null`).
 */
export function buildStepState(run: AlgorithmRun, rawStepIndex: number): SimulationStepState {
  const totalSteps = run.steps.length;
  const stepIndex = clampStepIndex(rawStepIndex, totalSteps);

  const colorMap = new Map<string, number | null>(run.nodes.map(node => [node.id, null]));
  for (let i = 0; i < stepIndex; i += 1) {
    const step = run.steps[i];
    if (colorMap.has(step.active_node)) {
      colorMap.set(step.active_node, step.assigned_color);
    }
  }

  const nodes: SubjectNode[] = run.nodes.map(node => ({
    ...node,
    color_id: colorMap.get(node.id) ?? null,
  }));

  const colorByNode: Record<string, number | null> = {};
  let coloredCount = 0;
  for (const node of nodes) {
    colorByNode[node.id] = node.color_id;
    if (node.color_id !== null) coloredCount += 1;
  }

  const currentStep = stepIndex > 0 ? run.steps[stepIndex - 1] : null;
  const activeNode = currentStep?.active_node ?? null;
  const activeSubject = activeNode ? (nodes.find(node => node.id === activeNode) ?? null) : null;

  const highlightedEdges = activeNode
    ? Array.from(
        new Set(
          run.edges
            .filter(edge => edge.source === activeNode || edge.target === activeNode)
            .map(edge => canonicalEdgeId(edge.source, edge.target)),
        ),
      )
    : [];

  const activeNeighbors: StepNeighborInfo[] = activeNode
    ? getNeighborEntries(activeNode, nodes, run.edges).map(entry => ({
        node: entry.node,
        weight: entry.weight,
        edgeId: entry.edgeId,
        colorId: entry.node.color_id,
      }))
    : [];

  return {
    stepIndex,
    totalSteps,
    nodes,
    colorByNode,
    activeNode,
    activeSubject,
    currentStep,
    highlightedEdges,
    activeNeighbors,
    coloredCount,
    degreeOrderRank: computeDegreeOrderRank(run.nodes),
  };
}

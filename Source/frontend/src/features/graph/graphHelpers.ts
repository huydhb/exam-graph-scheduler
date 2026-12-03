import type cytoscape from 'cytoscape';
import { slotColor, slotLabel } from '../../components/ui/slotColors';
import type { ConflictEdge, GraphLayout, SubjectNode } from './types';

export const LARGE_GRAPH_THRESHOLD = 100;

const UNCOLORED_BG = '#e2e8f0';
const UNCOLORED_BORDER = '#94a3b8';
const INK_DARK = '#152238';
const WHITE = '#ffffff';

/** Quy ước F06: đường kính đỉnh 32 + deg(v) * 3 px, tối đa 80 px. */
export function nodeDiameter(degree: number): number {
  return Math.min(80, 32 + Math.max(0, degree) * 3);
}

/** Độ dày cạnh tỉ lệ theo số sinh viên chung (1.5 px → 5.5 px). */
export function edgeWidth(weight: number, maxWeight: number): number {
  if (maxWeight <= 1) return 2;
  return Number((1.5 + (Math.max(1, weight) / maxWeight) * 4).toFixed(2));
}

/** Mã cạnh đối xứng không phụ thuộc chiều (u, v) hay (v, u). */
export function canonicalEdgeId(source: string, target: string): string {
  return source < target ? `${source}--${target}` : `${target}--${source}`;
}

/** Chuẩn hóa danh sách mã cạnh cần tô nổi (hỗ trợ cả dạng `A--B`, `A-B` hoặc đảo chiều). */
export function resolveEdgeSet(edges: readonly ConflictEdge[], inputs: readonly string[]): Set<string> {
  if (inputs.length === 0) return new Set();
  const bySingleHyphen = new Map<string, string>();
  const validCanonical = new Set<string>();

  for (const edge of edges) {
    const id = canonicalEdgeId(edge.source, edge.target);
    validCanonical.add(id);
    bySingleHyphen.set(`${edge.source}-${edge.target}`, id);
    bySingleHyphen.set(`${edge.target}-${edge.source}`, id);
  }

  const matched = new Set<string>();
  for (const raw of inputs) {
    if (validCanonical.has(raw)) {
      matched.add(raw);
      continue;
    }
    const doubleParts = raw.split('--');
    if (doubleParts.length === 2) {
      const normalized = canonicalEdgeId(doubleParts[0], doubleParts[1]);
      if (validCanonical.has(normalized)) {
        matched.add(normalized);
        continue;
      }
    }
    const mapped = bySingleHyphen.get(raw);
    if (mapped) matched.add(mapped);
  }
  return matched;
}

/** Danh sách các mã ca duy nhất đang xuất hiện trên đồ thị (sắp tăng dần). */
export function collectUsedColors(nodes: readonly SubjectNode[]): number[] {
  const colors = new Set<number>();
  for (const node of nodes) {
    if (node.color_id !== null) colors.add(node.color_id);
  }
  return [...colors].sort((a, b) => a - b);
}

export interface NeighborEntry {
  node: SubjectNode;
  weight: number;
  edgeId: string;
}

/** Lấy danh sách môn kề của `nodeId`, sắp theo số SV chung giảm dần. */
export function getNeighborEntries(
  nodeId: string,
  nodes: readonly SubjectNode[],
  edges: readonly ConflictEdge[],
): NeighborEntry[] {
  const byId = new Map(nodes.map(node => [node.id, node]));
  const result: NeighborEntry[] = [];
  for (const edge of edges) {
    if (edge.source !== nodeId && edge.target !== nodeId) continue;
    const neighborId = edge.source === nodeId ? edge.target : edge.source;
    const neighbor = byId.get(neighborId);
    if (!neighbor) continue;
    result.push({ node: neighbor, weight: edge.weight, edgeId: canonicalEdgeId(edge.source, edge.target) });
  }
  return result.sort((a, b) => b.weight - a.weight || a.node.id.localeCompare(b.node.id));
}

export interface CytoscapeElementsInput {
  nodes: readonly SubjectNode[];
  edges: readonly ConflictEdge[];
  components: readonly string[][];
  groupByComponent: boolean;
  showColors: boolean;
  selectedNodeId?: string | null;
  activeNode?: string | null;
  highlightedEdges?: readonly string[];
  conflictEdges?: readonly string[];
  cliqueNodes?: readonly string[];
}

/** Chuyển dữ liệu đồ thị từ API sang phần tử Cytoscape kèm class trạng thái (F03, F06, F07, F13). */
export function toCytoscapeElements(input: CytoscapeElementsInput): cytoscape.ElementDefinition[] {
  const {
    nodes,
    edges,
    components,
    groupByComponent,
    showColors,
    selectedNodeId = null,
    activeNode = null,
    highlightedEdges = [],
    conflictEdges = [],
    cliqueNodes = [],
  } = input;

  const elements: cytoscape.ElementDefinition[] = [];
  const clusterByNode = new Map<string, string>();
  if (groupByComponent && components.length > 0) {
    components.forEach((group, index) => {
      const clusterId = `cluster-${index}`;
      elements.push({
        data: { id: clusterId, label: `Cụm ${index + 1} (${group.length} môn)`, clusterIndex: index },
        classes: 'cluster',
        selectable: false,
        grabbable: false,
      });
      for (const nodeId of group) clusterByNode.set(nodeId, clusterId);
    });
  }

  const cliqueSet = new Set(cliqueNodes);
  const highlightedSet = resolveEdgeSet(edges, highlightedEdges);
  const conflictSet = resolveEdgeSet(edges, conflictEdges);
  const selectedNeighbors = new Set<string>();
  const selectedIncidentEdges = new Set<string>();

  if (selectedNodeId) {
    selectedNeighbors.add(selectedNodeId);
    for (const edge of edges) {
      if (edge.source === selectedNodeId || edge.target === selectedNodeId) {
        selectedNeighbors.add(edge.source);
        selectedNeighbors.add(edge.target);
        selectedIncidentEdges.add(canonicalEdgeId(edge.source, edge.target));
      }
    }
  }

  for (const node of nodes) {
    const colorId = showColors ? node.color_id : null;
    const isColored = colorId !== null;
    const bgColor = isColored ? slotColor(colorId) : UNCOLORED_BG;
    const borderColor = isColored ? bgColor : UNCOLORED_BORDER;
    const size = nodeDiameter(node.degree);
    const classes: string[] = ['subject', isColored ? 'colored' : 'uncolored'];

    if (node.id === activeNode) classes.push('active');
    if (cliqueSet.has(node.id)) classes.push('clique');
    if (selectedNodeId && !selectedNeighbors.has(node.id) && node.id !== activeNode && !cliqueSet.has(node.id)) {
      classes.push('dimmed');
    }

    elements.push({
      data: {
        id: node.id,
        label: node.id,
        name: node.name,
        studentCount: node.student_count,
        degree: node.degree,
        colorId,
        slotText: isColored ? slotLabel(colorId) : 'Chưa tô',
        bgColor,
        textColor: isColored ? WHITE : INK_DARK,
        borderColor,
        size,
        activeSize: Math.round(size * 1.25),
        parent: clusterByNode.get(node.id),
      },
      classes: classes.join(' '),
      selected: node.id === selectedNodeId,
    });
  }

  const maxWeight = edges.reduce((max, edge) => Math.max(max, edge.weight), 1);
  for (const edge of edges) {
    const id = canonicalEdgeId(edge.source, edge.target);
    const classes: string[] = [];
    const inClique = cliqueSet.has(edge.source) && cliqueSet.has(edge.target);
    if (highlightedSet.has(id) || selectedIncidentEdges.has(id)) classes.push('highlighted');
    if (inClique) classes.push('clique');
    if (conflictSet.has(id)) classes.push('conflict');
    if (selectedNodeId && !selectedIncidentEdges.has(id) && !conflictSet.has(id) && !inClique) {
      classes.push('dimmed');
    }

    elements.push({
      data: {
        id,
        source: edge.source,
        target: edge.target,
        weight: edge.weight,
        width: edgeWidth(edge.weight, maxWeight),
      },
      classes: classes.join(' '),
    });
  }

  return elements;
}

/** Cấu hình layout Cytoscape hỗ trợ tùy chọn giảm chuyển động và đồ thị > 100 đỉnh. */
export function buildLayoutOptions(
  layout: GraphLayout,
  options: { animate: boolean; nodeCount: number },
): cytoscape.LayoutOptions {
  const isLarge = options.nodeCount > LARGE_GRAPH_THRESHOLD;
  const animate = options.animate && !isLarge;
  const padding = 36;

  if (layout === 'circle') {
    return { name: 'circle', animate, animationDuration: animate ? 280 : 0, fit: true, padding };
  }
  if (layout === 'grid') {
    return { name: 'grid', animate, animationDuration: animate ? 280 : 0, fit: true, padding, condense: true };
  }
  const n = options.nodeCount;
  // Chạy đồng bộ tránh lỗi RAF của CoseLayout gọi renderer.notify sau khi component unmount.
  const base = {
    name: 'cose',
    animate: false,
    fit: true,
    padding,
    randomize: true,
    componentSpacing: 60,
  } as const;

  if (n <= 30) {
    return {
      ...base,
      idealEdgeLength: () => 110,
      nodeRepulsion: () => 1_000_000,
      edgeElasticity: () => 80,
      gravity: 0.2,
      nodeOverlap: 40,
      numIter: 2000,
    };
  }
  if (n <= LARGE_GRAPH_THRESHOLD) {
    return {
      ...base,
      idealEdgeLength: () => 90,
      nodeRepulsion: () => 400_000,
      gravity: 0.25,
      nodeOverlap: 40,
      numIter: 1500,
    };
  }
  return {
    ...base,
    idealEdgeLength: () => 70,
    nodeRepulsion: () => 400_000,
    gravity: 0.5,
    nodeOverlap: 60,
    numIter: 1000,
  };
}

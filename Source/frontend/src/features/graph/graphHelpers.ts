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
  const highlightedEndpoints = new Set<string>();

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

  if (highlightedSet.size > 0) {
    for (const edge of edges) {
      if (highlightedSet.has(canonicalEdgeId(edge.source, edge.target))) {
        highlightedEndpoints.add(edge.source);
        highlightedEndpoints.add(edge.target);
      }
    }
  }

  const hasFocusFilter = Boolean(selectedNodeId) || cliqueSet.size > 0;

  for (const node of nodes) {
    const colorId = showColors ? node.color_id : null;
    const isColored = colorId !== null;
    const bgColor = isColored ? slotColor(colorId) : UNCOLORED_BG;
    const borderColor = isColored ? bgColor : UNCOLORED_BORDER;
    const size = nodeDiameter(node.degree);
    const classes: string[] = ['subject', isColored ? 'colored' : 'uncolored'];

    if (node.id === activeNode) classes.push('active');
    if (cliqueSet.has(node.id)) classes.push('clique');
    const isFocusedNode =
      node.id === activeNode ||
      cliqueSet.has(node.id) ||
      selectedNeighbors.has(node.id) ||
      highlightedEndpoints.has(node.id);
    if (hasFocusFilter && !isFocusedNode) {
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
    const isHighlighted = highlightedSet.has(id) || selectedIncidentEdges.has(id);
    if (isHighlighted) classes.push('highlighted');
    if (inClique) classes.push('clique');
    if (conflictSet.has(id)) classes.push('conflict');
    if (hasFocusFilter && !isHighlighted && !inClique && !conflictSet.has(id)) {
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

export interface PositionedGridNode {
  id: string;
  x: number;
  y: number;
  radius: number;
}

export interface GridEdgeEndpoints {
  id: string;
  source: string;
  target: string;
}

/**
 * Tính độ lệch đường cong `unbundled-bezier` cho bố cục Lưới để cạnh không đi xuyên qua
 * đỉnh trung gian làm khuất số trọng số và không chồng nhãn trọng số tại cùng trung điểm.
 */
export function computeGridEdgeCurveOffsets(
  nodes: readonly PositionedGridNode[],
  edges: readonly GridEdgeEndpoints[],
): Map<string, number> {
  const offsets = new Map<string, number>();
  if (nodes.length < 3 || edges.length === 0) return offsets;

  const nodeById = new Map(nodes.map(node => [node.id, node]));
  let minX = Infinity;
  let maxX = -Infinity;
  let minY = Infinity;
  let maxY = -Infinity;
  for (const node of nodes) {
    if (node.x < minX) minX = node.x;
    if (node.x > maxX) maxX = node.x;
    if (node.y < minY) minY = node.y;
    if (node.y > maxY) maxY = node.y;
  }
  const centerX = (minX + maxX) / 2;
  const centerY = (minY + maxY) / 2;

  const straightMids: { id: string; midX: number; midY: number }[] = [];

  edges.forEach((edge, edgeIdx) => {
    const u = nodeById.get(edge.source);
    const v = nodeById.get(edge.target);
    if (!u || !v) return;

    const dx = v.x - u.x;
    const dy = v.y - u.y;
    const len = Math.hypot(dx, dy);
    if (len < 1) return;

    let blockedCount = 0;
    for (const w of nodes) {
      if (w.id === u.id || w.id === v.id) continue;
      const t = ((w.x - u.x) * dx + (w.y - u.y) * dy) / (len * len);
      if (t <= 0.05 || t >= 0.95) continue;
      const perpDist = Math.hypot(w.x - (u.x + t * dx), w.y - (u.y + t * dy));
      if (perpDist < w.radius + 14) {
        blockedCount += 1;
      }
    }

    const midX = (u.x + v.x) / 2;
    const midY = (u.y + v.y) / 2;

    if (blockedCount > 0) {
      let ox = 0;
      let oy = 0;
      if (Math.abs(dy) <= Math.abs(dx)) {
        oy = midY < centerY ? -1 : midY > centerY ? 1 : (edgeIdx % 2 === 0 ? -1 : 1);
      } else {
        ox = midX < centerX ? -1 : midX > centerX ? 1 : (edgeIdx % 2 === 0 ? -1 : 1);
      }
      const nx = -dy / len;
      const ny = dx / len;
      const sign = ox * nx + oy * ny >= 0 ? 1 : -1;
      const magnitude = Math.min(200, 48 + blockedCount * 48);
      offsets.set(edge.id, sign * magnitude);
    } else {
      straightMids.push({ id: edge.id, midX, midY });
    }
  });

  // Pass 2: tách các cạnh thẳng có trung điểm trùng hoặc quá gần nhau để tránh đè nhãn.
  const visited = new Set<string>();
  for (let i = 0; i < straightMids.length; i += 1) {
    const seed = straightMids[i];
    if (visited.has(seed.id)) continue;
    const group = [seed];
    visited.add(seed.id);
    for (let j = i + 1; j < straightMids.length; j += 1) {
      const other = straightMids[j];
      if (visited.has(other.id)) continue;
      if (Math.hypot(other.midX - seed.midX, other.midY - seed.midY) <= 24) {
        group.push(other);
        visited.add(other.id);
      }
    }
    if (group.length >= 2) {
      group.forEach((item, idx) => {
        const tier = Math.floor(idx / 2) + 1;
        const sign = idx % 2 === 0 ? 1 : -1;
        offsets.set(item.id, sign * tier * 44);
      });
    }
  }

  return offsets;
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
    // Chạy đồng bộ tránh rớt sự kiện `layoutstop` khi ngắt hoạt ảnh lúc bật/tắt Xem theo cụm.
    return {
      name: 'grid',
      animate: false,
      fit: true,
      padding,
      condense: false,
      avoidOverlap: true,
      avoidOverlapPadding: isLarge ? 16 : 36,
      spacingFactor: isLarge ? 1.05 : 1.35,
    };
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

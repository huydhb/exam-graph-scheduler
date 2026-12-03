import type { Algorithm, ConflictEdge, GraphResponse, SubjectNode } from './types';

// Dữ liệu minh họa chỉ dùng để dựng giao diện khi backend chưa nối API; không dùng cho số liệu báo cáo.

interface SeedNode {
  id: string;
  name: string;
  student_count: number;
  color_id: number | null;
}

/** Tính lại bậc, danh sách đỉnh cô lập và chỉ số đồ thị trực tiếp từ danh sách đỉnh và cạnh. */
function buildMockResponse(
  seedNodes: SeedNode[],
  edges: ConflictEdge[],
  components: string[][],
  algorithm: Algorithm | null,
): GraphResponse {
  const degrees = new Map<string, number>(seedNodes.map(node => [node.id, 0]));
  for (const edge of edges) {
    degrees.set(edge.source, (degrees.get(edge.source) ?? 0) + 1);
    degrees.set(edge.target, (degrees.get(edge.target) ?? 0) + 1);
  }

  const nodes: SubjectNode[] = seedNodes.map(node => ({
    ...node,
    degree: degrees.get(node.id) ?? 0,
    room_ids: [],
  }));
  const isolated = nodes.filter(node => node.degree === 0).map(node => node.id);
  const maxDegree = nodes.reduce((max, node) => Math.max(max, node.degree), 0);
  const v = nodes.length;
  const e = edges.length;
  const density = v >= 2 ? Number(((2 * e) / (v * (v - 1))).toFixed(4)) : 0;

  return {
    nodes,
    edges,
    metrics: { vertices: v, edges: e, density, max_degree: maxDegree, isolated },
    components: [...components].sort((a, b) => b.length - a.length),
    algorithm,
  };
}

/** Bộ Nhỏ: 10 môn, 18 cạnh (khớp số liệu minh họa ở Tổng quan và Tự xếp lịch). */
const smallNodes: SeedNode[] = [
  { id: 'M01', name: 'Giải tích 1', student_count: 120, color_id: 1 },
  { id: 'M02', name: 'Đại số tuyến tính', student_count: 110, color_id: 2 },
  { id: 'M03', name: 'Lập trình C', student_count: 105, color_id: 0 },
  { id: 'M04', name: 'Toán rời rạc', student_count: 92, color_id: 0 },
  { id: 'M05', name: 'Xác suất thống kê', student_count: 95, color_id: 2 },
  { id: 'M06', name: 'Cấu trúc dữ liệu', student_count: 98, color_id: 1 },
  { id: 'M07', name: 'Cơ sở dữ liệu', student_count: 122, color_id: 0 },
  { id: 'M08', name: 'Kiến trúc máy tính', student_count: 74, color_id: 1 },
  { id: 'M09', name: 'Mạng máy tính', student_count: 68, color_id: 0 },
  { id: 'M10', name: 'Hệ điều hành', student_count: 85, color_id: 2 },
];

const smallEdges: ConflictEdge[] = [
  { source: 'M01', target: 'M04', weight: 21 },
  { source: 'M04', target: 'M06', weight: 9 },
  { source: 'M01', target: 'M03', weight: 8 },
  { source: 'M07', target: 'M08', weight: 9 },
  { source: 'M08', target: 'M09', weight: 6 },
  { source: 'M03', target: 'M06', weight: 5 },
  { source: 'M02', target: 'M04', weight: 15 },
  { source: 'M03', target: 'M05', weight: 7 },
  { source: 'M04', target: 'M10', weight: 7 },
  { source: 'M09', target: 'M10', weight: 7 },
  { source: 'M02', target: 'M07', weight: 5 },
  { source: 'M07', target: 'M10', weight: 4 },
  { source: 'M01', target: 'M02', weight: 18 },
  { source: 'M05', target: 'M06', weight: 8 },
  { source: 'M08', target: 'M10', weight: 5 },
  { source: 'M06', target: 'M10', weight: 4 },
  { source: 'M02', target: 'M08', weight: 4 },
  { source: 'M02', target: 'M06', weight: 3 },
];

const smallGraph = buildMockResponse(
  smallNodes,
  smallEdges,
  [smallNodes.map(node => node.id)],
  'dsatur',
);

/** Bộ Bẫy: đồ thị Crown 8 đỉnh, 12 cạnh; thứ tự đầu vào A1, B1, A2, B2… */
const counterexampleNodes: SeedNode[] = ['A1', 'B1', 'A2', 'B2', 'A3', 'B3', 'A4', 'B4'].map(id => ({
  id,
  name: `Môn ${id}`,
  student_count: 40,
  color_id: id.startsWith('A') ? 0 : 1,
}));

const counterexampleEdges: ConflictEdge[] = [1, 2, 3, 4].flatMap(i =>
  [1, 2, 3, 4]
    .filter(j => j !== i)
    .map(j => ({ source: `A${i}`, target: `B${j}`, weight: 10 })),
);

const counterexampleGraph = buildMockResponse(
  counterexampleNodes,
  counterexampleEdges,
  [counterexampleNodes.map(node => node.id)],
  'dsatur',
);

/** Tạo bộ dữ liệu mô phỏng nhiều cụm liên thông với seed cố định để kiểm thử F03 và hiệu năng F06. */
function createClusteredMock(
  clusterSizes: number[],
  slotCount: number,
  seedInit: number,
  targetEdgesPerCluster: number[],
  prefix: string,
): GraphResponse {
  let seed = seedInit;
  const nextRand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 0x100000000;
  };

  const seedNodes: SeedNode[] = [];
  const edges: ConflictEdge[] = [];
  const components: string[][] = [];
  let counter = 1;

  clusterSizes.forEach((size, clusterIdx) => {
    const ids: string[] = [];
    const colorAt = (idx: number) => (size === 1 ? 0 : (idx + clusterIdx) % slotCount);
    for (let i = 0; i < size; i += 1) {
      const id = `${prefix}${String(counter).padStart(prefix === 'S' ? 3 : 2, '0')}`;
      counter += 1;
      ids.push(id);
      seedNodes.push({
        id,
        name: size === 1 ? 'Giáo dục thể chất (độc lập)' : `Học phần ${id}`,
        student_count: 45 + Math.floor(nextRand() * 95),
        color_id: colorAt(i),
      });
    }
    components.push(ids);
    if (size < 2) return;

    const seen = new Set<string>();
    const addEdge = (aIdx: number, bIdx: number) => {
      if (aIdx === bIdx || colorAt(aIdx) === colorAt(bIdx)) return;
      const u = ids[Math.min(aIdx, bIdx)];
      const v = ids[Math.max(aIdx, bIdx)];
      const key = `${u}--${v}`;
      if (seen.has(key)) return;
      seen.add(key);
      edges.push({ source: u, target: v, weight: 2 + Math.floor(nextRand() * 24) });
    };

    // Cây khung bảo đảm cụm liên thông đúng theo kích thước đã khai báo.
    for (let i = 1; i < size; i += 1) {
      let parent = Math.floor(nextRand() * i);
      if (colorAt(i) === colorAt(parent)) {
        parent = i - 1;
      }
      addEdge(parent, i);
    }

    const targetEdges = targetEdgesPerCluster[clusterIdx] ?? seen.size;
    const needed = Math.max(0, targetEdges - seen.size);
    if (needed === 0) return;

    const candidates: [number, number][] = [];
    for (let a = 0; a < size; a += 1) {
      for (let b = a + 1; b < size; b += 1) {
        if (colorAt(a) === colorAt(b)) continue;
        if (!seen.has(`${ids[a]}--${ids[b]}`)) {
          candidates.push([a, b]);
        }
      }
    }

    const pickCount = Math.min(needed, candidates.length);
    for (let k = 0; k < pickCount; k += 1) {
      const swapIdx = k + Math.floor(nextRand() * (candidates.length - k));
      [candidates[k], candidates[swapIdx]] = [candidates[swapIdx], candidates[k]];
      addEdge(candidates[k][0], candidates[k][1]);
    }
  });

  return buildMockResponse(seedNodes, edges, components, 'dsatur');
}

/** Bộ Vừa: 40 môn, 220 cạnh chia 3 thành phần liên thông (khớp datasets/mockData.ts và benchmark/mockData.ts). */
const mediumGraph = createClusteredMock([24, 15, 1], 7, 2026, [150, 70, 0], 'V');

/** Bộ Lớn: 150 môn, 2400 cạnh với seed cố định để kiểm thử mượt >100 đỉnh và ẩn nhãn cạnh (F06). */
const largeGraph = createClusteredMock([110, 38, 2], 14, 42, [2050, 349, 1], 'S');

const mockById: Record<string, GraphResponse> = {
  small: smallGraph,
  counterexample: counterexampleGraph,
  medium: mediumGraph,
  large: largeGraph,
};

export function mockGraphDataset(datasetId: string): GraphResponse {
  return mockById[datasetId] ?? smallGraph;
}

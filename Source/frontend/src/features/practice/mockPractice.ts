import type { Assignment, AutoCompleteResult, FeasibilityResult, GraphData, HintResult, SavePracticeResult, ValidationResult } from './types';

/**
 * Bản giả lập các API của F12 (`/api/validate`, `/api/hint`, `/api/feasibility`) để dựng giao diện khi chưa có backend.
 * Thuật toán thật do backend cài đặt; hàm ở đây chỉ cho kết quả đúng với đồ thị nhỏ.
 */

function adjacency(graph: GraphData): Map<string, Map<string, number>> {
  const map = new Map<string, Map<string, number>>(graph.nodes.map(node => [node.id, new Map()]));
  for (const edge of graph.edges) {
    map.get(edge.source)?.set(edge.target, edge.weight);
    map.get(edge.target)?.set(edge.source, edge.weight);
  }
  return map;
}

export function mockValidate(graph: GraphData, assignment: Assignment): ValidationResult {
  const conflicts = graph.edges
    .filter(edge => assignment[edge.source] !== undefined && assignment[edge.source] === assignment[edge.target])
    .map(edge => ({ a: edge.source, b: edge.target, student_count: edge.weight }));
  return { conflicts, unassigned: graph.nodes.map(node => node.id).filter(id => assignment[id] === undefined), heavy_students: 0 };
}

interface Candidate { subject_id: string; dsat: number; degree: number }

function candidatesOf(graph: GraphData, assignment: Assignment): Candidate[] {
  const adj = adjacency(graph);
  return graph.nodes.map(node => node.id).filter(id => assignment[id] === undefined).map(id => {
    const neighbors = [...(adj.get(id)?.keys() ?? [])];
    return { subject_id: id, dsat: new Set(neighbors.filter(n => assignment[n] !== undefined).map(n => assignment[n])).size, degree: neighbors.length };
  });
}

/** Một bước DSATUR trên lịch đang xếp: môn d_sat lớn nhất (bằng nhau thì bậc lớn hơn, rồi thứ tự đầu vào). */
export function mockHint(graph: GraphData, assignment: Assignment, k: number): HintResult {
  const adj = adjacency(graph);
  const validation = mockValidate(graph, assignment);
  if (validation.conflicts.length > 0) {
    const worst = [...validation.conflicts].sort((x, y) => y.student_count - x.student_count)[0];
    for (const subject of [worst.a, worst.b]) {
      const used = new Set([...(adj.get(subject)?.keys() ?? [])].filter(n => assignment[n] !== undefined).map(n => assignment[n]));
      const target = Array.from({ length: k }, (_, c) => c).find(c => !used.has(c));
      if (target !== undefined) {
        return { type: 'fix_conflict', actions: [{ subject_id: subject, from_color: assignment[subject], to_color: target }],
          explanation: `${worst.a} và ${worst.b} có ${worst.student_count} sinh viên chung. Chuyển ${subject} sang Ca ${target + 1}.`, candidates: [] };
      }
    }
    return { type: 'fix_conflict', actions: [], explanation: `${worst.a} và ${worst.b} trùng sinh viên và không còn ca trống. Hãy gỡ một môn về danh sách chờ hoặc tăng K.`, candidates: [] };
  }
  const candidates = candidatesOf(graph, assignment).sort((x, y) => y.dsat - x.dsat || y.degree - x.degree);
  if (candidates.length === 0) {
    const used = new Set(Object.values(assignment)).size;
    return { type: 'done', actions: [], explanation: `Đã xếp xong, dùng ${used} ca.`, candidates: [] };
  }
  const pick = candidates[0];
  const used = new Set([...(adj.get(pick.subject_id)?.keys() ?? [])].filter(n => assignment[n] !== undefined).map(n => assignment[n]));
  const target = Array.from({ length: k }, (_, c) => c).find(c => !used.has(c));
  if (target === undefined) {
    return { type: 'need_new_slot', actions: [], explanation: `${pick.subject_id} có đủ ${k} ca bị môn kề chiếm. Cần mở thêm Ca ${k + 1}.`, candidates: candidates.slice(0, 5) };
  }
  return { type: 'assign', actions: [{ subject_id: pick.subject_id, from_color: null, to_color: target }],
    explanation: `Đỉnh có d_sat = ${pick.dsat}. Ca ${target + 1} là màu hợp lệ đầu tiên cho các môn kề đã xếp.`, candidates: candidates.slice(0, 5) };
}

/** Clique lớn nhất bằng cách thử mọi tập con (đủ nhanh với ≤ 20 môn). */
function maxClique(graph: GraphData): string[] {
  const adj = adjacency(graph);
  const ids = graph.nodes.map(node => node.id);
  let best: string[] = [];
  for (let mask = 1; mask < 1 << ids.length; mask++) {
    const subset = ids.filter((_, i) => mask & (1 << i));
    if (subset.length <= best.length) continue;
    if (subset.every((a, i) => subset.slice(i + 1).every(b => adj.get(a)?.has(b)))) best = subset;
  }
  return best;
}

/** Tô nốt các môn chưa xếp bằng DSATUR trong K ca; `null` nếu có môn không còn ca hợp lệ. */
function completeWithin(graph: GraphData, start: Assignment, k: number): Assignment | null {
  const adj = adjacency(graph);
  const assignment = { ...start };
  for (;;) {
    const next = candidatesOf(graph, assignment).sort((x, y) => y.dsat - x.dsat || y.degree - x.degree)[0];
    if (!next) return assignment;
    const used = new Set([...(adj.get(next.subject_id)?.keys() ?? [])].filter(n => assignment[n] !== undefined).map(n => assignment[n]));
    const color = Array.from({ length: k }, (_, c) => c).find(c => !used.has(c));
    if (color === undefined) return null;
    assignment[next.subject_id] = color;
  }
}

export function mockFeasibility(graph: GraphData, assignment: Assignment, k: number, respectCurrent: boolean): FeasibilityResult {
  const start = respectCurrent ? assignment : {};
  if (Object.values(start).some(color => color >= k) || mockValidate(graph, start).conflicts.length > 0) {
    return { result: 'no', reason: 'Lịch đang xếp đã có xung đột hoặc dùng ca vượt quá K.', clique: [], sample_assignment: null };
  }
  const sample = completeWithin(graph, start, k);
  if (sample) return { result: 'yes', reason: `Xếp được trong ${k} ca.`, clique: [], sample_assignment: sample };
  const clique = maxClique(graph);
  if (!respectCurrent && clique.length > k) {
    return { result: 'no', reason: `${clique.join(', ')} đôi một trùng sinh viên, nên cần ít nhất ${clique.length} ca.`, clique, sample_assignment: null };
  }
  return { result: 'unknown', reason: `Thuật toán tham lam chưa tìm được lịch trong ${k} ca và chưa chứng minh được là không thể.`, clique: [], sample_assignment: null };
}

/** Bộ Lớn (150 môn): minh họa trường hợp bộ kiểm tra hết thời gian, mới xác lập được cận dưới bằng clique 9 môn. */
export function mockLargeFeasibility(k: number): FeasibilityResult {
  const clique = Array.from({ length: 9 }, (_, i) => `L${String(i + 1).padStart(3, '0')}`);
  if (k < clique.length) {
    return { result: 'no', reason: `Đã tìm được ${clique.length} môn đôi một trùng sinh viên, nên cần ít nhất ${clique.length} ca.`, clique, sample_assignment: null };
  }
  return { result: 'unknown', reason: 'Đã hết thời gian tìm kiếm trước khi tìm được lịch hợp lệ hoặc chứng minh vô nghiệm. Clique 9 môn mới xác lập cận dưới.', clique, sample_assignment: null };
}

/** Giả lập `POST /api/practice/auto-complete`: điền tiếp phần còn lại bằng DSATUR (không giới hạn K). */
export function mockAutoComplete(graph: GraphData, start: Assignment): AutoCompleteResult {
  const conflicts = mockValidate(graph, start).conflicts;
  if (conflicts.length > 0) {
    throw new Error(`Lịch đang xếp có xung đột (${conflicts[0].a} và ${conflicts[0].b}), hãy gỡ xung đột trước.`);
  }
  const adj = adjacency(graph);
  const assignment = { ...start };
  for (;;) {
    const next = candidatesOf(graph, assignment).sort((x, y) => y.dsat - x.dsat || y.degree - x.degree)[0];
    if (!next) break;
    const used = new Set([...(adj.get(next.subject_id)?.keys() ?? [])].filter(n => assignment[n] !== undefined).map(n => assignment[n]));
    let color = 0;
    while (used.has(color)) color++;
    assignment[next.subject_id] = color;
  }
  return { assignment, colors_used: new Set(Object.values(assignment)).size };
}

export function mockSavePractice(assignment: Assignment): SavePracticeResult {
  return {
    run_id: `manual-mock-${Date.now()}`,
    algorithm: 'manual',
    metrics: { colors_used: new Set(Object.values(assignment)).size, total_conflicts: 0, is_valid: true },
  };
}

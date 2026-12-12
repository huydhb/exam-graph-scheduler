export interface GraphNode { id: string; name: string; student_count: number }
export interface GraphEdge { source: string; target: string; weight: number }
export interface GraphData { nodes: GraphNode[]; edges: GraphEdge[] }

/** Lịch đang xếp: mã môn → số ca (0 = Ca 1). Môn chưa xếp không có trong đối tượng. */
export type Assignment = Record<string, number>;

export interface ValidationResult {
  conflicts: { a: string; b: string; student_count: number }[];
  unassigned: string[];
  heavy_students: number;
}

export type HintType = 'assign' | 'fix_conflict' | 'swap' | 'need_new_slot' | 'done';

export interface HintAction { subject_id: string; from_color: number | null; to_color: number }

export interface HintResult {
  type: HintType;
  /** Chạy lần lượt các phần tử; `swap` có hai phần tử (đổi môn chặn trước, xếp môn mới sau). */
  actions: HintAction[];
  explanation: string;
  candidates: { subject_id: string; dsat: number; degree: number }[];
}

export interface FeasibilityResult {
  result: 'yes' | 'no' | 'unknown';
  reason: string;
  clique: string[];
  sample_assignment: Assignment | null;
}

export interface AutoCompleteResult {
  assignment: Assignment;
  colors_used: number;
}

export interface SavePracticeResult {
  run_id: string;
  algorithm: string;
  metrics: { colors_used: number; total_conflicts: number; is_valid: boolean };
}

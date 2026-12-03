// Hợp đồng JSON dùng chung giữa SQLite, FastAPI và frontend: tên trường snake_case.
// Mỗi interface ở đây tương ứng một lớp Pydantic trong Source/backend/app/schemas/.
// Đổi tên trường ở đây thì phải đổi ở backend và báo nhóm trong Pull Request.
// colors_used là "số ca thuật toán dùng" (cận trên của sắc số), không gọi là sắc số.

export interface HealthResponse { status: 'ok'; service: string; version: string }

// ── Đồ thị (F02, F03) ──────────────────────────────────────────────
export interface SubjectNode {
  id: string;
  name: string;
  student_count: number;
  degree: number;
  color_id: number | null; // null khi chưa tô; ca hiển thị là color_id + 1
  room_ids: string[];
}
export interface ConflictEdge { source: string; target: string; weight: number }
export interface GraphMetrics {
  vertices: number;
  edges: number;
  density: number;
  max_degree: number;
  isolated: string[];
}
export interface GraphResponse {
  nodes: SubjectNode[];
  edges: ConflictEdge[];
  metrics: GraphMetrics;
  components: string[][];
  algorithm?: Algorithm | null;
}

// ── Chạy thuật toán và mô phỏng (F04, F07) ─────────────────────────
export type Algorithm = 'welsh_powell' | 'dsatur' | 'manual';
export interface StepLog {
  step: number;
  algorithm: Algorithm;
  active_node: string;
  is_fixed: boolean; // true: bước khóa ca cố định (F11)
  dsat_value: number | null; // null với Welsh–Powell
  dsat_snapshot: Record<string, number> | null; // d_sat các đỉnh chưa tô; null với Welsh–Powell
  assigned_color: number;
  explanation: string;
}
export interface RunMetrics {
  colors_used: number;
  execution_time_ms: number;
  total_conflicts: number;
  is_valid: boolean;
}
export interface AlgorithmRun {
  run_id: string;
  algorithm: Algorithm;
  nodes: SubjectNode[];
  edges: ConflictEdge[];
  steps: StepLog[];
  metrics: RunMetrics;
}
export interface RunRequest { algorithm: 'welsh_powell' | 'dsatur'; dataset_id?: string | null }

// ── Dữ liệu và nhập file (F01, F10) ────────────────────────────────
export type DatasetSource = 'sample' | 'upload';
export type RowResult = 'valid' | 'normalized' | 'duplicate' | 'missing_mssv' | 'formula_blocked';
export interface Dataset { dataset_id: string; name: string; source: DatasetSource; seed: number | null; created_at: string }
export interface DatasetSummary { students: number; subjects: number; enrollments: number; rooms: number }
export interface PreviewRow { row: number; mssv: string; ma_mon: string; ten_mon?: string | null; result?: RowResult | null }
export interface ImportIssue { file?: 'registration' | 'rooms' | null; row?: number | null; column?: string | null; message: string }
export interface ImportResult {
  dataset_id: string;
  summary: DatasetSummary;
  preview: PreviewRow[];
  errors: ImportIssue[];
  warnings: ImportIssue[];
  can_use: boolean;
}
export interface SampleDataset {
  dataset_id: string;
  name: string;
  subjects: number;
  students: number;
  edges: number;
  rooms?: number | null;
  description?: string | null;
}

// ── Thiết lập kỳ thi (F11) ─────────────────────────────────────────
export interface SlotTime { start: string; end: string } // HH:MM, giờ Việt Nam
export interface Room { room_id: string; capacity: number; building?: string | null; active: boolean }
export interface FixedAssignment { subject_id: string; color_id: number }
export interface ExamConfig {
  start_date: string; // YYYY-MM-DD
  days_off: string[];
  slots_per_day: number;
  slot_times: SlotTime[];
  max_slots: number; // giới hạn K
  rooms: Room[];
  fixed_assignments: FixedAssignment[];
  max_exams_per_day: number;
}

// ── Lịch thi và phân phòng (F05, F09, F15) ─────────────────────────
export interface RoomAllocation { subject_id: string; room_id: string | null; student_count: number }
export interface SlotSchedule { color_id: number; date: string; start: string; end: string; allocations: RoomAllocation[] }
export interface ScheduleWarning { color_id: number; message: string; shortage?: number | null }
export interface HeavyStudent { mssv: string; date: string; subject_ids: string[] }
export interface Schedule { run_id?: string | null; slots: SlotSchedule[]; warnings: ScheduleWarning[]; heavy_students?: HeavyStudent[] }
export interface MoveRequest { subject_id: string; to_color: number; dry_run: boolean; force: boolean }
export interface MoveConflict { with: string; student_ids: string[] }
export interface MoveResponse { ok: boolean; conflicts: MoveConflict[]; heavy_students?: HeavyStudent[] }
export interface StudentExam {
  subject_id: string;
  subject_name: string;
  color_id: number;
  date: string;
  start: string;
  end: string;
  room_id?: string | null;
}
export interface StudentSchedule { mssv: string; full_name?: string | null; exams: StudentExam[] }

// ── Tự xếp lịch (F12) ──────────────────────────────────────────────
export interface AssignmentRequest { assignment: Record<string, number>; k?: number | null }
export interface FeasibilityRequest extends AssignmentRequest { respect_current: boolean }
export interface ConflictPair { a: string; b: string; student_count: number }
export interface ValidationResult { conflicts: ConflictPair[]; unassigned: string[]; heavy_students: number }
export interface FeasibilityResult {
  result: 'yes' | 'no' | 'unknown'; // yes = Được, no = Không, unknown = Chưa kết luận
  reason: string;
  clique: string[];
  sample_assignment: Record<string, number> | null;
}
export interface HintAction { subject_id: string; from_color: number | null; to_color: number }
export interface HintCandidate { subject_id: string; dsat: number; degree: number }
export interface Hint {
  type: 'assign' | 'fix_conflict' | 'swap' | 'need_new_slot' | 'done';
  actions: HintAction[]; // swap: 2 phần tử theo thứ tự thực hiện; need_new_slot/done: []
  explanation: string;
  candidates: HintCandidate[];
}
export interface AutoCompleteResult { assignment: Record<string, number>; colors_used: number }

// ── Phân tích và so sánh (F08, F13, F14) ───────────────────────────
export interface LowerBound {
  clique: string[];
  lower_bound: number;
  is_exact: boolean;
  welsh_powell_colors: number;
  dsatur_colors: number;
  welsh_powell_optimal: boolean;
  dsatur_optimal: boolean;
  explanation: string;
}
export interface RandomOrders {
  n: number;
  seed: number;
  histogram: Record<string, number>; // khóa là số ca (chuỗi)
  best: number;
  worst: number;
  mean: number;
  welsh_powell_colors: number;
  dsatur_colors: number;
}
export interface BenchmarkDataset { id: string; vertices: number; students: number; edges: number; density: number }
export interface BenchmarkResult {
  algorithm: Algorithm;
  colors_used: number;
  execution_time_ms: number;
  peak_rooms: number;
  total_allocations: number;
  heavy_students: number;
  is_valid: boolean;
}
export interface Benchmark { dataset: BenchmarkDataset; lower_bound?: number | null; results: BenchmarkResult[] }

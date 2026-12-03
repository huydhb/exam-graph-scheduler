import type { AlgorithmRun } from '../types';

// Ví dụ nhỏ trong báo cáo: SV1 {A,B}, SV2 {A,C}, SV3 {B,C}, SV4 {C,D}.
// Bậc: A=2, B=2, C=3, D=1. DSATUR dùng 3 ca. Dữ liệu minh họa để Huy dựng trình mô phỏng (F07)
// trước khi backend xong; khuôn JSON giống hệt kết quả POST /api/runs.
export const sampleDsaturRun: AlgorithmRun = {
  run_id: 'mock-dsatur',
  algorithm: 'dsatur',
  nodes: [
    { id: 'A', name: 'Môn A', student_count: 2, degree: 2, color_id: 1, room_ids: [] },
    { id: 'B', name: 'Môn B', student_count: 2, degree: 2, color_id: 2, room_ids: [] },
    { id: 'C', name: 'Môn C', student_count: 3, degree: 3, color_id: 0, room_ids: [] },
    { id: 'D', name: 'Môn D', student_count: 1, degree: 1, color_id: 1, room_ids: [] },
  ],
  edges: [
    { source: 'A', target: 'B', weight: 1 },
    { source: 'A', target: 'C', weight: 1 },
    { source: 'B', target: 'C', weight: 1 },
    { source: 'C', target: 'D', weight: 1 },
  ],
  steps: [
    { step: 1, algorithm: 'dsatur', active_node: 'C', is_fixed: false, dsat_value: 0,
      dsat_snapshot: { A: 0, B: 0, C: 0, D: 0 }, assigned_color: 0,
      explanation: 'Mọi môn có d_sat = 0, chọn C vì bậc lớn nhất (3). Gán Ca 1.' },
    { step: 2, algorithm: 'dsatur', active_node: 'A', is_fixed: false, dsat_value: 1,
      dsat_snapshot: { A: 1, B: 1, D: 1 }, assigned_color: 1,
      explanation: 'A, B, D đều có d_sat = 1; A và B cùng bậc 2 lớn hơn D, chọn A theo thứ tự đầu vào. Ca 1 đã bị C chiếm nên gán Ca 2.' },
    { step: 3, algorithm: 'dsatur', active_node: 'B', is_fixed: false, dsat_value: 2,
      dsat_snapshot: { B: 2, D: 1 }, assigned_color: 2,
      explanation: 'B có d_sat = 2 lớn nhất vì kề Ca 1 (C) và Ca 2 (A). Ca 1, Ca 2 đã bị chiếm nên gán Ca 3.' },
    { step: 4, algorithm: 'dsatur', active_node: 'D', is_fixed: false, dsat_value: 1,
      dsat_snapshot: { D: 1 }, assigned_color: 1,
      explanation: 'D chỉ kề C (Ca 1), nên gán Ca 2.' },
  ],
  metrics: { colors_used: 3, execution_time_ms: 0.21, total_conflicts: 0, is_valid: true },
};

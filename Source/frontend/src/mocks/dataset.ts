import type { ConflictEdge, SubjectNode } from '../types';

// Dữ liệu minh họa chỉ để dựng giao diện khi API chưa xong. Không dùng làm số liệu báo cáo.
// Tên trường theo hợp đồng JSON (snake_case); degree tính từ danh sách cạnh bên dưới.
export const courses: SubjectNode[] = [
  { id: 'M01', name: 'Lý thuyết đồ thị', student_count: 60, degree: 2, color_id: null, room_ids: [] },
  { id: 'M02', name: 'Cơ sở dữ liệu', student_count: 80, degree: 3, color_id: null, room_ids: [] },
  { id: 'M03', name: 'Cấu trúc dữ liệu', student_count: 65, degree: 3, color_id: null, room_ids: [] },
  { id: 'M04', name: 'Lập trình hướng đối tượng', student_count: 90, degree: 3, color_id: null, room_ids: [] },
  { id: 'M05', name: 'Toán rời rạc', student_count: 70, degree: 3, color_id: null, room_ids: [] },
  { id: 'M06', name: 'Xác suất thống kê', student_count: 55, degree: 2, color_id: null, room_ids: [] },
];

export const edges: ConflictEdge[] = [
  { source: 'M01', target: 'M02', weight: 12 },
  { source: 'M01', target: 'M03', weight: 8 },
  { source: 'M02', target: 'M03', weight: 20 },
  { source: 'M02', target: 'M04', weight: 14 },
  { source: 'M03', target: 'M05', weight: 9 },
  { source: 'M04', target: 'M05', weight: 10 },
  { source: 'M04', target: 'M06', weight: 6 },
  { source: 'M05', target: 'M06', weight: 7 },
];

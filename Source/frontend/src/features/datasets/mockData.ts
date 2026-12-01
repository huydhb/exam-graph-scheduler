import type { SampleDataset } from './types';

/** Số liệu mẫu cho tới khi `GET /api/datasets/samples` sẵn sàng; không dùng cho báo cáo. */
export const mockSamples: SampleDataset[] = [
  { dataset_id: 'small', name: 'Bộ Nhỏ', subjects: 10, students: 312, edges: 18, rooms: 6, description: '10 môn · 312 sinh viên · 18 cạnh' },
  { dataset_id: 'medium', name: 'Bộ Vừa', subjects: 40, students: 800, edges: 220, rooms: 12, description: '40 môn · dùng để thử so sánh' },
  { dataset_id: 'large', name: 'Bộ Lớn', subjects: 150, students: 3000, edges: 2400, rooms: 30, description: '150 môn · dùng để thử hiệu năng' },
  { dataset_id: 'counterexample', name: 'Bộ Bẫy', subjects: 8, students: 80, edges: 12, rooms: 4, description: '8 môn · đồ thị Crown, thứ tự A1, B1, A2, B2…' },
];

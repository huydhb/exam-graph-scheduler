import type { Course, ConflictEdge } from '../types';

export const courses: Course[] = [
  { id: 'M01', name: 'Lý thuyết đồ thị', studentCount: 60 },
  { id: 'M02', name: 'Cơ sở dữ liệu', studentCount: 80 },
  { id: 'M03', name: 'Cấu trúc dữ liệu', studentCount: 65 },
  { id: 'M04', name: 'Lập trình hướng đối tượng', studentCount: 90 },
  { id: 'M05', name: 'Toán rời rạc', studentCount: 70 },
  { id: 'M06', name: 'Xác suất thống kê', studentCount: 55 },
];

export const edges: ConflictEdge[] = [
  { source: 'M01', target: 'M02', sharedStudents: 12 },
  { source: 'M01', target: 'M03', sharedStudents: 8 },
  { source: 'M02', target: 'M03', sharedStudents: 20 },
  { source: 'M02', target: 'M04', sharedStudents: 14 },
  { source: 'M03', target: 'M05', sharedStudents: 9 },
  { source: 'M04', target: 'M05', sharedStudents: 10 },
  { source: 'M04', target: 'M06', sharedStudents: 6 },
  { source: 'M05', target: 'M06', sharedStudents: 7 },
];

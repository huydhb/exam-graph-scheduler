import type { GraphData } from './types';

/**
 * Đồ thị mẫu 10 môn (18 cạnh) cho tới khi `GET /api/graph` sẵn sàng; không dùng cho báo cáo.
 * M01, M02, M04 đôi một trùng sinh viên nên cần ít nhất 3 ca; lịch 3 ca hợp lệ là
 * {M03, M04, M07, M09} / {M01, M06, M08} / {M02, M05, M10}, khớp màn Tự xếp lịch trên Figma.
 */
export const mockGraph: GraphData = {
  nodes: [
    { id: 'M01', name: 'Giải tích 1', student_count: 120 },
    { id: 'M02', name: 'Đại số tuyến tính', student_count: 110 },
    { id: 'M03', name: 'Lập trình C', student_count: 105 },
    { id: 'M04', name: 'Toán rời rạc', student_count: 92 },
    { id: 'M05', name: 'Xác suất thống kê', student_count: 95 },
    { id: 'M06', name: 'Cấu trúc dữ liệu', student_count: 98 },
    { id: 'M07', name: 'Cơ sở dữ liệu', student_count: 122 },
    { id: 'M08', name: 'Kiến trúc máy tính', student_count: 74 },
    { id: 'M09', name: 'Mạng máy tính', student_count: 68 },
    { id: 'M10', name: 'Hệ điều hành', student_count: 85 },
  ],
  edges: [
    { source: 'M01', target: 'M04', weight: 21 }, { source: 'M04', target: 'M06', weight: 9 }, { source: 'M01', target: 'M03', weight: 8 },
    { source: 'M07', target: 'M08', weight: 9 }, { source: 'M08', target: 'M09', weight: 6 }, { source: 'M03', target: 'M06', weight: 5 },
    { source: 'M02', target: 'M04', weight: 15 }, { source: 'M03', target: 'M05', weight: 7 }, { source: 'M04', target: 'M10', weight: 7 },
    { source: 'M09', target: 'M10', weight: 7 }, { source: 'M02', target: 'M07', weight: 5 }, { source: 'M07', target: 'M10', weight: 4 },
    { source: 'M01', target: 'M02', weight: 18 }, { source: 'M05', target: 'M06', weight: 8 }, { source: 'M08', target: 'M10', weight: 5 },
    { source: 'M06', target: 'M10', weight: 4 }, { source: 'M02', target: 'M08', weight: 4 }, { source: 'M02', target: 'M06', weight: 3 },
  ],
};

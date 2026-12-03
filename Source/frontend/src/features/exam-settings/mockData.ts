import type { ExamSettings, SubjectOption } from './types';

/** Giá trị mẫu cho tới khi `GET /api/config` sẵn sàng, khớp màn Thiết lập trên Figma. */
export const mockSettings: ExamSettings = {
  start_date: '2026-12-07',
  days_off: ['saturday', 'sunday'],
  slots_per_day: 3,
  slot_times: [
    { start: '07:30', end: '09:30' },
    { start: '10:00', end: '12:00' },
    { start: '13:30', end: '15:30' },
  ],
  max_slots: 3,
  rooms: [
    { room_id: 'A101', capacity: 120 }, { room_id: 'A102', capacity: 120 }, { room_id: 'A103', capacity: 120 },
    { room_id: 'B201', capacity: 110 }, { room_id: 'B202', capacity: 100 }, { room_id: 'B203', capacity: 60 },
  ],
  fixed_assignments: [{ subject_id: 'M03', color_id: 0 }],
  max_exams_per_day: 2,
};

/** Danh sách môn của bộ Nhỏ để chọn khi khóa ca; về sau lấy từ `GET /api/graph`. */
export const mockSubjects: SubjectOption[] = [
  { subject_id: 'M01', subject_name: 'Giải tích 1' },
  { subject_id: 'M02', subject_name: 'Đại số tuyến tính' },
  { subject_id: 'M03', subject_name: 'Lập trình C' },
  { subject_id: 'M04', subject_name: 'Toán rời rạc' },
  { subject_id: 'M05', subject_name: 'Xác suất thống kê' },
  { subject_id: 'M06', subject_name: 'Cấu trúc dữ liệu' },
  { subject_id: 'M07', subject_name: 'Cơ sở dữ liệu' },
  { subject_id: 'M08', subject_name: 'Kiến trúc máy tính' },
  { subject_id: 'M09', subject_name: 'Mạng máy tính' },
  { subject_id: 'M10', subject_name: 'Hệ điều hành' },
];

/** Các cặp môn có sinh viên chung của bộ Nhỏ (khớp đồ thị mẫu ở trang Tự xếp lịch). */
export const mockConflictPairs: [string, string][] = 'M01-M04 M04-M06 M01-M03 M07-M08 M08-M09 M03-M06 M02-M04 M03-M05 M04-M10 M09-M10 M02-M07 M07-M10 M01-M02 M05-M06 M08-M10 M06-M10 M02-M08 M02-M06'
  .split(' ').map(pair => pair.split('-') as [string, string]);

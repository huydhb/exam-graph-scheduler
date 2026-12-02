import { fetchSettings, fetchSubjects } from '../exam-settings/api';
import { examDate } from '../exam-settings/calendar';
import type { ExamSettings } from '../exam-settings/types';
import type {
  ExportInfo, HeavyStudent, MoveRequest, MoveResult, Schedule, ScheduleAllocation, StudentExam, StudentSchedule,
} from './types';

/**
 * Lịch thi mẫu cho tới khi `GET /api/schedule` sẵn sàng; không dùng cho báo cáo.
 * `color_id` 0, 4, 8 rơi vào Thứ Hai Ca 1, Thứ Ba Ca 2, Thứ Tư Ca 3 (3 ca mỗi ngày), khớp hình trên Figma.
 */
const initialAllocations: Record<number, ScheduleAllocation[]> = {
  0: [
    { subject_id: 'M03', room_id: 'A103', student_count: 105 },
    { subject_id: 'M04', room_id: 'B201', student_count: 92 },
    { subject_id: 'M07', room_id: 'A101', student_count: 120 },
    { subject_id: 'M07', room_id: 'A102', student_count: 2 },
    { subject_id: 'M09', room_id: 'B202', student_count: 68 },
  ],
  4: [
    { subject_id: 'M01', room_id: 'A101', student_count: 120 },
    { subject_id: 'M06', room_id: 'A102', student_count: 98 },
    { subject_id: 'M08', room_id: 'A103', student_count: 74 },
  ],
  8: [
    { subject_id: 'M02', room_id: 'A101', student_count: 110 },
    { subject_id: 'M05', room_id: 'A102', student_count: 95 },
    { subject_id: 'M10', room_id: 'A103', student_count: 85 },
  ],
};

/** 21 sinh viên đầu học cả M01 và M04 (hai môn xung đột); các sinh viên còn lại chỉ học môn ở ca khác nhau. */
const enrollments: Record<string, string[]> = {};
const mssv = (n: number) => `521010${String(n).padStart(4, '0')}`;
for (let n = 1; n <= 21; n++) enrollments[mssv(n)] = ['M04', 'M01'];
enrollments[mssv(22)] = ['M03', 'M06'];
enrollments[mssv(23)] = ['M07', 'M02'];
enrollments[mssv(24)] = ['M09', 'M08', 'M05'];
enrollments[mssv(25)] = ['M03', 'M10'];

const fullNames: Record<string, string> = { [mssv(1)]: 'Nguyễn Văn An', [mssv(2)]: 'Trần Thị Bình', [mssv(3)]: 'Lê Hoàng Cường' };

let state: Record<number, ScheduleAllocation[]> = structuredClone(initialAllocations);

function colorOf(subjectId: string): number | null {
  for (const [color, list] of Object.entries(state)) if (list.some(item => item.subject_id === subjectId)) return Number(color);
  return null;
}

function slotOf(settings: ExamSettings, colorId: number) {
  const perDay = settings.slots_per_day;
  return { date: examDate(settings.start_date, settings.days_off, Math.floor(colorId / perDay)) ?? '', time: settings.slot_times[colorId % perDay] };
}

export async function mockSchedule(): Promise<Schedule> {
  const settings = await fetchSettings();
  const slots = Object.entries(state)
    .filter(([, list]) => list.length > 0)
    .map(([color, allocations]) => {
      const { date, time } = slotOf(settings, Number(color));
      return { color_id: Number(color), date, start: time?.start ?? '', end: time?.end ?? '', allocations };
    })
    .sort((a, b) => a.color_id - b.color_id);
  return { slots, warnings: [] };
}

function heavyStudents(settings: ExamSettings): HeavyStudent[] {
  const result: HeavyStudent[] = [];
  for (const [id, subjectIds] of Object.entries(enrollments)) {
    const byDate = new Map<string, string[]>();
    for (const subjectId of subjectIds) {
      const color = colorOf(subjectId);
      if (color === null) continue;
      const { date } = slotOf(settings, color);
      byDate.set(date, [...(byDate.get(date) ?? []), subjectId]);
    }
    for (const [date, list] of byDate) if (list.length >= settings.max_exams_per_day) result.push({ mssv: id, date, subject_ids: list });
  }
  return result;
}

export async function mockMove(request: MoveRequest): Promise<MoveResult> {
  const settings = await fetchSettings();
  const from = colorOf(request.subject_id);
  if (from === null) throw new Error(`Không tìm thấy môn ${request.subject_id} trong lịch.`);
  const mine = new Set(Object.entries(enrollments).filter(([, list]) => list.includes(request.subject_id)).map(([id]) => id));
  const conflicts = [...new Set((state[request.to_color] ?? []).map(item => item.subject_id))]
    .filter(other => other !== request.subject_id)
    .map(other => ({ with: other, student_ids: Object.entries(enrollments).filter(([id, list]) => mine.has(id) && list.includes(other)).map(([id]) => id) }))
    .filter(conflict => conflict.student_ids.length > 0);

  if (conflicts.length > 0 && !request.force) return { ok: false, conflicts };
  if (request.dry_run || from === request.to_color) return { ok: true, conflicts: [], heavy_students: heavyStudents(settings) };

  const moving = state[from].filter(item => item.subject_id === request.subject_id);
  state[from] = state[from].filter(item => item.subject_id !== request.subject_id);
  state[request.to_color] = [...(state[request.to_color] ?? []), ...moving];
  return { ok: true, conflicts, heavy_students: heavyStudents(settings) };
}

/**
 * Giả lập bước phân phòng First-Fit Decreasing (F05) bằng danh sách phòng ở trang Thiết lập:
 * môn đông xếp trước; phòng nhỏ nhất vừa đủ; môn quá đông thì lấy các phòng lớn nhất; hết phòng thì để `room_id = null`.
 */
export async function mockAllocateRooms(): Promise<Schedule> {
  const settings = await fetchSettings();
  const rooms = settings.rooms.filter(room => room.active !== false && room.capacity > 0);
  for (const color of Object.keys(state).map(Number)) {
    const totals = new Map<string, number>();
    for (const item of state[color]) totals.set(item.subject_id, (totals.get(item.subject_id) ?? 0) + item.student_count);
    const free = [...rooms].sort((a, b) => a.capacity - b.capacity);
    const next: ScheduleAllocation[] = [];
    for (const [subjectId, students] of [...totals].sort((a, b) => b[1] - a[1])) {
      const fit = free.findIndex(room => room.capacity >= students);
      if (fit >= 0) {
        next.push({ subject_id: subjectId, room_id: free.splice(fit, 1)[0].room_id, student_count: students });
        continue;
      }
      let remaining = students;
      while (remaining > 0 && free.length > 0) {
        const room = free.pop()!;
        const take = Math.min(room.capacity, remaining);
        next.push({ subject_id: subjectId, room_id: room.room_id, student_count: take });
        remaining -= take;
      }
      if (remaining > 0) next.push({ subject_id: subjectId, room_id: null, student_count: remaining });
    }
    state[color] = next;
  }
  return mockSchedule();
}

export async function mockStudentSchedule(id: string): Promise<StudentSchedule> {
  const subjectIds = enrollments[id];
  if (!subjectIds) throw new Error('Không tìm thấy sinh viên.');
  const [settings, subjects] = await Promise.all([fetchSettings(), fetchSubjects()]);
  const exams: StudentExam[] = subjectIds.flatMap(subjectId => {
    const color = colorOf(subjectId);
    if (color === null) return [];
    const { date, time } = slotOf(settings, color);
    const allocation = state[color].find(item => item.subject_id === subjectId);
    return [{ subject_id: subjectId, subject_name: subjects.find(s => s.subject_id === subjectId)?.subject_name ?? subjectId, color_id: color, date, start: time?.start ?? '', end: time?.end ?? '', room_id: allocation?.room_id ?? null }];
  }).sort((a, b) => `${a.date}${a.start}`.localeCompare(`${b.date}${b.start}`));
  if (exams.length === 0) throw new Error('Chưa có lịch thi.');
  return { mssv: id, full_name: fullNames[id] ?? null, exams };
}

/** Chưa dựng được .xlsx ở trình duyệt nên bản mẫu tải về dạng .csv. */
export async function mockExport(): Promise<{ info: ExportInfo; blob: Blob }> {
  const [schedule, subjects] = await Promise.all([mockSchedule(), fetchSubjects()]);
  const name = (id: string) => subjects.find(s => s.subject_id === id)?.subject_name ?? id;
  const rows = schedule.slots.flatMap(slot => slot.allocations.map(a => [slot.date, `${slot.start}-${slot.end}`, a.subject_id, name(a.subject_id), a.room_id ?? '', a.student_count].join(',')));
  const csv = `﻿ngay,gio,ma_mon,ten_mon,phong,so_sv\r\n${rows.join('\r\n')}\r\n`;
  const subjectCount = new Set(schedule.slots.flatMap(slot => slot.allocations.map(a => a.subject_id))).size;
  return { info: { file_name: 'lich-thi-examgraph.csv', subjects: subjectCount }, blob: new Blob([csv], { type: 'text/csv;charset=utf-8' }) };
}

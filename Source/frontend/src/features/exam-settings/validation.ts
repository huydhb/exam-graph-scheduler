import { toMinutes } from './calendar';
import type { ExamSettings, SlotTime } from './types';

export interface SlotStatus { tone: 'success' | 'danger' | 'neutral'; label: string }

export interface SettingsValidation {
  /** Trạng thái của từng ca trong bảng giờ thi. */
  slotStatuses: SlotStatus[];
  /** Lỗi của bảng giờ thi (hiện ngay dưới bảng). */
  slotErrors: string[];
  /** Lỗi chung (K, ngày nghỉ, ngày bắt đầu…). */
  generalErrors: string[];
  /** Lỗi từng dòng phòng; `null` là hợp lệ. */
  roomIssues: (string | null)[];
  /** Lỗi từng dòng khóa ca; `null` là hợp lệ. */
  lockIssues: (string | null)[];
  isValid: boolean;
}

/** F11: ca không được chồng giờ, giờ kết thúc phải sau giờ bắt đầu. */
export function validateSlots(slots: SlotTime[]): { statuses: SlotStatus[]; errors: string[] } {
  const statuses: SlotStatus[] = slots.map(() => ({ tone: 'success', label: 'Hợp lệ' }));
  const errors: string[] = [];
  const ranges = slots.map(slot => ({ start: toMinutes(slot.start), end: toMinutes(slot.end) }));
  const usable = ranges.map(range => range.start !== null && range.end !== null && range.end > range.start);

  ranges.forEach((range, index) => {
    if (range.start === null || range.end === null) {
      statuses[index] = { tone: 'danger', label: 'Thiếu giờ' };
      errors.push(`Ca ${index + 1} chưa có giờ bắt đầu hoặc giờ kết thúc.`);
    } else if (range.end <= range.start) {
      statuses[index] = { tone: 'danger', label: 'Giờ không hợp lệ' };
      errors.push(`Ca ${index + 1} phải kết thúc sau giờ bắt đầu.`);
    }
  });

  for (let later = 1; later < slots.length; later++) {
    for (let earlier = 0; earlier < later; earlier++) {
      const a = ranges[earlier];
      const b = ranges[later];
      if (!usable[earlier] || !usable[later] || a.start === null || a.end === null || b.start === null || b.end === null) continue;
      if (a.start < b.end && b.start < a.end) {
        if (statuses[later].tone === 'success') statuses[later] = { tone: 'danger', label: `Chồng với Ca ${earlier + 1}` };
        if (statuses[earlier].tone === 'success') statuses[earlier] = { tone: 'neutral', label: '—' };
        errors.push(b.start >= a.start
          ? `Ca ${later + 1} bắt đầu lúc ${slots[later].start}, trước lúc Ca ${earlier + 1} kết thúc (${slots[earlier].end}).`
          : `Ca ${earlier + 1} và Ca ${later + 1} chồng giờ.`);
      }
    }
  }
  return { statuses, errors };
}

export function validateSettings(settings: ExamSettings, conflictPairs: [string, string][] = []): SettingsValidation {
  const { statuses: slotStatuses, errors: slotErrors } = validateSlots(settings.slot_times);
  const generalErrors: string[] = [];

  if (!/^\d{4}-\d{2}-\d{2}$/.test(settings.start_date) || Number.isNaN(Date.parse(settings.start_date))) {
    generalErrors.push('Ngày bắt đầu kỳ thi không hợp lệ.');
  }
  if (!Number.isInteger(settings.max_slots) || settings.max_slots < 1) {
    generalErrors.push('Số ca tối đa K phải là số nguyên từ 1 trở lên.');
  }
  if (settings.days_off.length >= 7) {
    generalErrors.push('Phải còn ít nhất một ngày thi trong tuần.');
  }
  if (!Number.isInteger(settings.max_exams_per_day) || settings.max_exams_per_day < 1) {
    generalErrors.push('Số môn tối đa mỗi ngày phải là số nguyên từ 1 trở lên.');
  }

  const seenRooms = new Set<string>();
  const roomIssues = settings.rooms.map(room => {
    const id = room.room_id.trim().toLowerCase();
    let issue: string | null = null;
    if (id === '') issue = 'Mã phòng không được để trống.';
    else if (seenRooms.has(id)) issue = `Mã phòng ${room.room_id.trim()} bị trùng.`;
    else if (!Number.isInteger(room.capacity) || room.capacity <= 0) issue = `Sức chứa phòng ${room.room_id.trim()} phải là số nguyên dương.`;
    seenRooms.add(id);
    return issue;
  });

  const seenSubjects = new Set<string>();
  const lockIssues = settings.fixed_assignments.map(lock => {
    let issue: string | null = null;
    if (lock.subject_id === '') issue = 'Chưa chọn môn thi.';
    else if (seenSubjects.has(lock.subject_id)) issue = `Môn ${lock.subject_id} đã được khóa ở dòng khác.`;
    else if (lock.color_id < 0 || lock.color_id >= settings.max_slots) issue = `Môn ${lock.subject_id} nằm ngoài Ca 1 đến Ca ${settings.max_slots}.`;
    if (lock.subject_id !== '') seenSubjects.add(lock.subject_id);
    return issue;
  });

  // F11: hai môn khóa cùng một ca không được có sinh viên chung.
  settings.fixed_assignments.forEach((lock, index) => {
    if (lockIssues[index] !== null) return;
    const other = settings.fixed_assignments.slice(0, index).find(item => item.color_id === lock.color_id
      && conflictPairs.some(([a, b]) => (a === lock.subject_id && b === item.subject_id) || (b === lock.subject_id && a === item.subject_id)));
    if (other) lockIssues[index] = `${other.subject_id} và ${lock.subject_id} có sinh viên chung nên không thể khóa cùng một ca.`;
  });

  const isValid = slotErrors.length === 0 && generalErrors.length === 0
    && roomIssues.every(issue => issue === null) && lockIssues.every(issue => issue === null);
  return { slotStatuses, slotErrors, generalErrors, roomIssues, lockIssues, isValid };
}

import type { SlotTime, Weekday } from './types';

export const weekdays: { id: Weekday; short: string; long: string }[] = [
  { id: 'monday', short: 'T2', long: 'Thứ hai' },
  { id: 'tuesday', short: 'T3', long: 'Thứ ba' },
  { id: 'wednesday', short: 'T4', long: 'Thứ tư' },
  { id: 'thursday', short: 'T5', long: 'Thứ năm' },
  { id: 'friday', short: 'T6', long: 'Thứ sáu' },
  { id: 'saturday', short: 'T7', long: 'Thứ bảy' },
  { id: 'sunday', short: 'CN', long: 'Chủ nhật' },
];

const jsDayToWeekday: Weekday[] = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];

const pad = (value: number) => String(value).padStart(2, '0');

export function toMinutes(value: string): number | null {
  const match = /^(\d{2}):(\d{2})$/.exec(value);
  if (!match) return null;
  const minutes = Number(match[1]) * 60 + Number(match[2]);
  return Number(match[1]) < 24 && Number(match[2]) < 60 ? minutes : null;
}

export function fromMinutes(total: number): string {
  const clamped = Math.min(Math.max(total, 0), 23 * 60 + 59);
  return `${pad(Math.floor(clamped / 60))}:${pad(clamped % 60)}`;
}

/** Giờ mặc định của ba ca đầu theo đặc tả F11. */
const presetSlots: SlotTime[] = [{ start: '07:30', end: '09:30' }, { start: '09:45', end: '11:45' }, { start: '13:30', end: '15:30' }];

/** Ca mặc định khi thêm ca thứ `index`: dùng giờ F11 nếu không chồng ca trước, nếu không thì nối sau 15 phút, dài 2 giờ. */
export function defaultSlot(previous?: SlotTime, index = 0): SlotTime {
  const previousEnd = previous ? toMinutes(previous.end) : null;
  const preset = presetSlots[index];
  if (preset && (previousEnd === null || (toMinutes(preset.start) ?? 0) >= previousEnd)) return { ...preset };
  if (previousEnd === null) return { ...presetSlots[0] };
  return { start: fromMinutes(previousEnd + 15), end: fromMinutes(previousEnd + 15 + 120) };
}

/**
 * Ngày thi thứ `dayIndex` (bắt đầu từ 0) kể từ `startDate`, chỉ đếm những ngày không nằm trong `daysOff`.
 * Trả về `null` khi ngày bắt đầu không hợp lệ hoặc tuần không còn ngày thi nào.
 */
export function examDate(startDate: string, daysOff: Weekday[], dayIndex: number): string | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(startDate);
  if (!match || daysOff.length >= 7) return null;
  const cursor = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]));
  if (Number.isNaN(cursor.getTime())) return null;
  let remaining = dayIndex;
  for (let guard = 0; guard < 4000; guard++) {
    if (!daysOff.includes(jsDayToWeekday[cursor.getDay()])) {
      if (remaining === 0) return `${cursor.getFullYear()}-${pad(cursor.getMonth() + 1)}-${pad(cursor.getDate())}`;
      remaining -= 1;
    }
    cursor.setDate(cursor.getDate() + 1);
  }
  return null;
}

function parseIso(iso: string): Date {
  const [year, month, day] = iso.split('-').map(Number);
  return new Date(year, month - 1, day);
}

function toIso(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

/** Tên thứ viết hoa từng chữ: 2026-12-07 → "Thứ Hai". */
export function weekdayName(iso: string): string {
  const id = jsDayToWeekday[parseIso(iso).getDay()];
  return (weekdays.find(day => day.id === id)?.long ?? '').replace(/(^|\s)\p{L}/gu, letter => letter.toUpperCase());
}

/** Ngày thứ Hai của tuần chứa `iso` (tuần bắt đầu từ thứ Hai). */
export function mondayOf(iso: string): string {
  const date = parseIso(iso);
  date.setDate(date.getDate() - ((date.getDay() + 6) % 7));
  return toIso(date);
}

/** 2026-12-07 → 07/12/2026 */
export function formatDate(iso: string | null): string {
  const match = iso ? /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso) : null;
  return match ? `${match[3]}/${match[2]}/${match[1]}` : '—';
}

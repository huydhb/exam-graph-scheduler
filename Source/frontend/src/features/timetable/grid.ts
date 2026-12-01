import { examDate, mondayOf } from '../exam-settings/calendar';
import type { Weekday } from '../exam-settings/types';
import type { ScheduleAllocation } from './types';

export interface GridDay { dayIndex: number; date: string }
export interface GridWeek { label: string; days: GridDay[] }

function shortDate(iso: string) {
  const [year, month, day] = iso.split('-');
  return { year, month, day };
}

/** "Tuần 07–11/12/2026", hoặc đầy đủ hai tháng khi tuần vắt qua tháng/năm. */
function weekLabel(first: string, last: string): string {
  const a = shortDate(first);
  const b = shortDate(last);
  if (a.year === b.year && a.month === b.month) return `Tuần ${a.day}–${b.day}/${b.month}/${b.year}`;
  if (a.year === b.year) return `Tuần ${a.day}/${a.month}–${b.day}/${b.month}/${b.year}`;
  return `Tuần ${a.day}/${a.month}/${a.year}–${b.day}/${b.month}/${b.year}`;
}

/**
 * Chia các ngày thi thành từng tuần (thứ Hai đến Chủ nhật), bỏ ngày nghỉ.
 * Mỗi tuần hiện đủ các ngày thi, kể cả ngày chưa có môn, tới hết tuần chứa ô cuối cùng đang dùng.
 */
export function buildWeeks(startDate: string, daysOff: Weekday[], slotsPerDay: number, lastColorId: number): GridWeek[] {
  const lastDayIndex = Math.max(Math.floor(lastColorId / Math.max(slotsPerDay, 1)), 0);
  const lastDate = examDate(startDate, daysOff, lastDayIndex);
  if (!lastDate) return [];
  const lastWeek = mondayOf(lastDate);
  const weeks = new Map<string, GridDay[]>();
  for (let dayIndex = 0; dayIndex <= lastDayIndex + 7; dayIndex++) {
    const date = examDate(startDate, daysOff, dayIndex);
    if (!date) break;
    const monday = mondayOf(date);
    if (monday > lastWeek) break;
    weeks.set(monday, [...(weeks.get(monday) ?? []), { dayIndex, date }]);
  }
  return [...weeks.values()].map(days => ({ label: weekLabel(days[0].date, days[days.length - 1].date), days }));
}

export interface SubjectCardData { subject_id: string; rooms: string[]; students: number; missingRoom: boolean }

/** Gộp các dòng phân phòng của cùng một môn trong một ô thành một thẻ. */
export function toCards(allocations: ScheduleAllocation[]): SubjectCardData[] {
  const cards = new Map<string, SubjectCardData>();
  for (const item of allocations) {
    const card = cards.get(item.subject_id) ?? { subject_id: item.subject_id, rooms: [], students: 0, missingRoom: false };
    if (item.room_id) card.rooms.push(item.room_id); else card.missingRoom = true;
    card.students += item.student_count;
    cards.set(item.subject_id, card);
  }
  return [...cards.values()];
}

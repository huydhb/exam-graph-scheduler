import type { RoomConfig } from '../exam-settings/types';
import type { ScheduleSlot } from './types';

export type RoomStatus = 'assigned' | 'split' | 'short';

export interface RoomPlacement { room_id: string; count: number; capacity: number | null }

export interface RoomRow {
  subject_id: string;
  students: number;
  placements: RoomPlacement[];
  /** Số sinh viên chưa có phòng trong ca này. */
  missing: number;
  status: RoomStatus;
}

/** Bảng phân phòng của một ca: môn đông xếp trước, đúng thứ tự First-Fit Decreasing. */
export function buildRoomRows(slot: ScheduleSlot, rooms: RoomConfig[]): RoomRow[] {
  const capacity = new Map(rooms.map(room => [room.room_id, room.capacity]));
  const rows = new Map<string, RoomRow>();
  for (const item of slot.allocations) {
    const row = rows.get(item.subject_id) ?? { subject_id: item.subject_id, students: 0, placements: [], missing: 0, status: 'assigned' as RoomStatus };
    row.students += item.student_count;
    if (item.room_id) row.placements.push({ room_id: item.room_id, count: item.student_count, capacity: capacity.get(item.room_id) ?? null });
    else row.missing += item.student_count;
    rows.set(item.subject_id, row);
  }
  for (const row of rows.values()) row.status = row.missing > 0 ? 'short' : row.placements.length > 1 ? 'split' : 'assigned';
  return [...rows.values()].sort((a, b) => b.students - a.students);
}

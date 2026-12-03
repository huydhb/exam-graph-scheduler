export interface SlotTime { start: string; end: string }

export interface RoomConfig {
  room_id: string;
  capacity: number;
  building?: string;
  active?: boolean;
}

/** Môn bị khóa vào một ca cố định (`color_id` 0 = Ca 1). */
export interface FixedAssignment { subject_id: string; color_id: number }

export type Weekday = 'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday' | 'saturday' | 'sunday';

/** Khớp `GET/PUT /api/config` (F11). */
export interface ExamSettings {
  start_date: string;
  days_off: Weekday[];
  slots_per_day: number;
  slot_times: SlotTime[];
  max_slots: number;
  rooms: RoomConfig[];
  fixed_assignments: FixedAssignment[];
  max_exams_per_day: number;
}

export interface SubjectOption { subject_id: string; subject_name: string }

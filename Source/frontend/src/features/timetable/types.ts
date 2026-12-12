export interface ScheduleAllocation {
  subject_id: string;
  /** `null` khi ca này thiếu phòng cho môn. */
  room_id: string | null;
  student_count: number;
}

/** Một ô (ngày × ca trong ngày); `color_id = ngày × số_ca_mỗi_ngày + ca`. */
export interface ScheduleSlot {
  color_id: number;
  date: string;
  start: string;
  end: string;
  allocations: ScheduleAllocation[];
}

export interface Schedule {
  run_id?: string | null;
  slots: ScheduleSlot[];
  warnings: { color_id: number; message: string; shortage?: number | null }[];
  heavy_students?: HeavyStudent[];
}

export interface Conflict { with: string; student_ids: string[] }

/** Sinh viên có từ `max_exams_per_day` môn thi trong cùng một ngày. Backend cần trả danh sách này. */
export interface HeavyStudent { mssv: string; date: string; subject_ids: string[] }

export interface MoveResult {
  ok: boolean;
  conflicts: Conflict[];
  heavy_students?: HeavyStudent[];
}

export interface MoveRequest { subject_id: string; to_color: number; dry_run: boolean; force: boolean }

export interface StudentExam {
  subject_id: string;
  subject_name: string;
  color_id: number;
  date: string;
  start: string;
  end: string;
  room_id: string | null;
}

export interface StudentSchedule { mssv: string; full_name: string | null; exams: StudentExam[] }

export interface ExportInfo { file_name: string; subjects: number }

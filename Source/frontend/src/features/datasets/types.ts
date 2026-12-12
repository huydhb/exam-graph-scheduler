/** Kết quả kiểm tra từng dòng trong bảng xem trước (cột "Kết quả"). */
export type RowResult = 'valid' | 'normalized' | 'duplicate' | 'missing_mssv' | 'formula_blocked';

export interface PreviewRow {
  row: number;
  mssv: string;
  ma_mon: string;
  ten_mon: string;
  /** Schema hiện tại của backend chưa có trường này; khi thiếu, giao diện tự suy ra từ `errors`. */
  result?: RowResult;
}

export interface ImportError {
  /** Tệp bị lỗi: đăng ký thi hay danh sách phòng. */
  /** Có thể thiếu nếu backend chưa trả; khi đó suy ra từ cột bị lỗi. */
  file?: 'registration' | 'rooms';
  /** Không có `row` nghĩa là lỗi cả tệp (ví dụ thiếu cột). */
  row?: number;
  column?: string;
  message: string;
}

export interface ImportResult {
  dataset_id: string;
  summary: { students: number; subjects: number; enrollments: number; rooms: number };
  preview: PreviewRow[];
  errors: ImportError[];
  warnings: { message: string }[];
  can_use: boolean;
}

export interface SampleDataset {
  dataset_id: string;
  name: string;
  subjects: number;
  students: number;
  edges: number;
  rooms?: number;
  description?: string;
}

export interface ActiveDatasetInfo {
  dataset_id: string;
  name: string;
  source: 'sample' | 'upload';
  subjects: number;
  students: number;
  edges: number;
  rooms: number;
}

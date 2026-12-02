import type { ImportError, PreviewRow, RowResult } from './types';

export type DisplayResult = RowResult | 'invalid';

/** Tệp gây lỗi: dùng `file` nếu backend trả, nếu không thì đoán theo cột (suc_chua, ma_phong là tệp phòng). */
export function fileOf(error: ImportError): 'registration' | 'rooms' {
  return error.file ?? (error.column === 'suc_chua' || error.column === 'ma_phong' ? 'rooms' : 'registration');
}

/** Kết quả của một dòng xem trước, kể cả khi backend không trả `result`. */
export function resultOf(row: PreviewRow, errors: ImportError[]): DisplayResult {
  if (row.result) return row.result;
  const error = errors.find(item => item.row === row.row && fileOf(item) === 'registration');
  if (!error) return 'valid';
  return error.column === 'mssv' ? 'missing_mssv' : 'invalid';
}

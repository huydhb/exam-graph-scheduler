import type { ImportError, ImportResult, PreviewRow, RowResult } from './types';

/**
 * Giả lập `POST /api/datasets/import` khi chưa có backend: đọc thật tệp .csv ở trình duyệt
 * và kiểm tra theo quy tắc F01 (cột bắt buộc, chuẩn hóa mã môn, bỏ dòng trùng, chặn ô công thức).
 * Tệp .xlsx chưa đọc được nên trả về một bản xem trước mẫu hợp lệ.
 */

const FORMULA_START = /^[=+\-@]/;
const MAX_PREVIEW_ROWS = 50;

function splitCsvLine(line: string): string[] {
  const cells: string[] = [];
  let current = '';
  let quoted = false;
  for (let i = 0; i < line.length; i++) {
    const char = line[i];
    if (quoted) {
      if (char === '"' && line[i + 1] === '"') { current += '"'; i++; }
      else if (char === '"') quoted = false;
      else current += char;
    } else if (char === '"') quoted = true;
    else if (char === ',' || char === ';') { cells.push(current); current = ''; }
    else current += char;
  }
  cells.push(current);
  return cells.map(cell => cell.trim());
}

async function readCsv(file: File): Promise<{ header: string[]; rows: string[][] } | null> {
  if (!/\.csv$/i.test(file.name)) return null;
  const text = (await file.text()).replace(/^﻿/, '');
  const lines = text.split(/\r?\n/).filter(line => line.trim() !== '');
  if (lines.length === 0) return { header: [], rows: [] };
  return { header: splitCsvLine(lines[0]).map(cell => cell.toLowerCase().replace(/\s+/g, '_')), rows: lines.slice(1).map(splitCsvLine) };
}

const REGISTRATION_COLUMNS: [string, string][] = [['mssv', 'MSSV'], ['ma_mon', 'Mã môn']];
const ROOM_COLUMNS: [string, string][] = [['ma_phong', 'Mã phòng'], ['suc_chua', 'Sức chứa']];

function missingColumns(header: string[], required: [string, string][]): string[] {
  return required.filter(([key]) => !header.includes(key)).map(([, label]) => label);
}

const sampleRows: PreviewRow[] = [
  { row: 2, mssv: '5210100001', ma_mon: 'M01', ten_mon: 'Giải tích 1', result: 'valid' },
  { row: 3, mssv: '5210100001', ma_mon: 'M04', ten_mon: 'Toán rời rạc', result: 'valid' },
  { row: 4, mssv: '5210100002', ma_mon: 'M02', ten_mon: 'Đại số tuyến tính', result: 'normalized' },
  { row: 5, mssv: '5210100001', ma_mon: 'M01', ten_mon: 'Giải tích 1', result: 'duplicate' },
];

function sampleResult(): ImportResult {
  return {
    dataset_id: 'upload-mock',
    summary: { students: 2, subjects: 3, enrollments: 3, rooms: 6 },
    preview: sampleRows,
    errors: [],
    warnings: [{ message: 'Mã môn đã được chuyển thành chữ hoa.' }, { message: 'Các dòng trùng cặp MSSV và mã môn được bỏ qua.' }],
    can_use: true,
  };
}

export async function mockImport(registration: File, rooms: File | null): Promise<ImportResult> {
  const registrationCsv = await readCsv(registration);
  const roomsCsv = rooms ? await readCsv(rooms) : null;
  if (!registrationCsv && !roomsCsv) return sampleResult();

  const errors: ImportError[] = [];
  const preview: PreviewRow[] = [];
  const seen = new Set<string>();
  const students = new Set<string>();
  const subjects = new Set<string>();
  let enrollments = 0;
  let normalized = false;
  let duplicated = false;

  if (registrationCsv) {
    const missing = missingColumns(registrationCsv.header, REGISTRATION_COLUMNS);
    if (missing.length > 0) {
      errors.push({ file: 'registration', message: `Thiếu cột ${missing.join(', ')} trong tệp đăng ký thi.` });
    } else {
      const col = (name: string) => registrationCsv.header.indexOf(name);
      registrationCsv.rows.forEach((cells, index) => {
        const rowNumber = index + 2;
        const mssv = cells[col('mssv')] ?? '';
        const rawCode = cells[col('ma_mon')] ?? '';
        const name = col('ten_mon') >= 0 ? cells[col('ten_mon')] ?? '' : '';
        const code = rawCode.replace(/\s+/g, '').toUpperCase();
        let result: RowResult = 'valid';
        if ([mssv, rawCode, name].some(cell => FORMULA_START.test(cell))) {
          result = 'formula_blocked';
          errors.push({ file: 'registration', row: rowNumber, message: 'Ô bắt đầu bằng =, +, - hoặc @ bị chặn để tránh chèn công thức.' });
        } else if (mssv === '') {
          result = 'missing_mssv';
          errors.push({ file: 'registration', row: rowNumber, column: 'mssv', message: 'Thiếu MSSV.' });
        } else if (seen.has(`${mssv}|${code}`)) {
          result = 'duplicate';
          duplicated = true;
        } else {
          if (code !== rawCode) { result = 'normalized'; normalized = true; }
          seen.add(`${mssv}|${code}`);
          students.add(mssv);
          subjects.add(code);
          enrollments += 1;
        }
        if (preview.length < MAX_PREVIEW_ROWS) preview.push({ row: rowNumber, mssv: mssv || '—', ma_mon: code || '—', ten_mon: name || '—', result });
      });
    }
  }

  let roomCount = 0;
  if (roomsCsv) {
    const missing = missingColumns(roomsCsv.header, ROOM_COLUMNS);
    if (missing.length > 0) {
      errors.push({ file: 'rooms', message: `Thiếu cột ${missing.join(', ')} trong tệp phòng.` });
    } else {
      const capacityIndex = roomsCsv.header.indexOf('suc_chua');
      roomsCsv.rows.forEach((cells, index) => {
        if (!/^[1-9]\d*$/.test(cells[capacityIndex] ?? '')) {
          errors.push({ file: 'rooms', row: index + 2, column: 'suc_chua', message: 'Sức chứa phải là số nguyên dương.' });
        } else roomCount += 1;
      });
    }
  }

  const warnings: { message: string }[] = [];
  if (normalized) warnings.push({ message: 'Mã môn đã được chuyển thành chữ hoa.' });
  if (duplicated) warnings.push({ message: 'Các dòng trùng cặp MSSV và mã môn được bỏ qua.' });

  return {
    dataset_id: 'upload-mock',
    summary: { students: students.size, subjects: subjects.size, enrollments, rooms: roomCount },
    preview,
    errors,
    warnings,
    can_use: errors.length === 0 && registrationCsv !== null,
  };
}

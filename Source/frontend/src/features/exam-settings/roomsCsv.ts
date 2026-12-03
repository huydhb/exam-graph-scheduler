import type { RoomConfig } from './types';

/** Đọc danh sách phòng từ .csv theo sheet `phong` của F01: ma_phong, suc_chua, toa_nha (không bắt buộc). */
export function parseRoomsCsv(text: string): RoomConfig[] {
  const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/).filter(line => line.trim() !== '');
  const split = (line: string) => line.split(/[,;]/).map(cell => cell.trim().replace(/^"|"$/g, ''));
  const header = split(lines[0] ?? '').map(cell => cell.toLowerCase());
  const id = header.indexOf('ma_phong');
  const capacity = header.indexOf('suc_chua');
  const building = header.indexOf('toa_nha');
  if (id < 0 || capacity < 0) throw new Error('Tệp phòng phải có cột ma_phong và suc_chua.');
  return lines.slice(1).map((line, index) => {
    const cells = split(line);
    if (!cells[id] || !/^[1-9]\d*$/.test(cells[capacity] ?? '')) throw new Error(`Dòng ${index + 2}: thiếu mã phòng hoặc sức chứa không phải số nguyên dương.`);
    return { room_id: cells[id], capacity: Number(cells[capacity]), building: building >= 0 ? cells[building] : undefined, active: true };
  });
}

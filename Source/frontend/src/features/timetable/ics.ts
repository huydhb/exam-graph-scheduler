import type { StudentSchedule } from './types';

const VIETNAM_UTC_OFFSET_HOURS = 7;
const MAX_LINE_BYTES = 75;
const pad = (value: number) => String(value).padStart(2, '0');

/** Giờ Việt Nam (UTC+7) → dạng UTC `YYYYMMDDTHHMMSSZ`; trừ 7 giờ trên ngày giờ thật nên ca sớm tự lùi sang ngày trước. */
export function toUtcStamp(date: string, time: string): string | null {
  const d = /^(\d{4})-(\d{2})-(\d{2})$/.exec(date);
  const t = /^(\d{2}):(\d{2})$/.exec(time);
  if (!d || !t) return null;
  const utc = new Date(Date.UTC(Number(d[1]), Number(d[2]) - 1, Number(d[3]), Number(t[1]) - VIETNAM_UTC_OFFSET_HOURS, Number(t[2])));
  return `${utc.getUTCFullYear()}${pad(utc.getUTCMonth() + 1)}${pad(utc.getUTCDate())}T${pad(utc.getUTCHours())}${pad(utc.getUTCMinutes())}00Z`;
}

/** Ký tự `\`, `;`, `,` và xuống dòng trong nội dung phải thêm `\` phía trước (RFC 5545). */
export function escapeText(value: string): string {
  return value.replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
}

/** Cắt dòng dài hơn 75 byte UTF-8, dòng tiếp theo bắt đầu bằng một khoảng trắng. */
export function foldLine(line: string): string {
  const encoder = new TextEncoder();
  if (encoder.encode(line).length <= MAX_LINE_BYTES) return line;
  const parts: string[] = [];
  let current = '';
  let limit = MAX_LINE_BYTES;
  for (const char of line) {
    if (encoder.encode(current + char).length > limit) {
      parts.push(current);
      current = char;
      limit = MAX_LINE_BYTES - 1;
    } else current += char;
  }
  parts.push(current);
  return parts.join('\r\n ');
}

/** F15: lịch thi cá nhân dạng `.ics`, mỗi dòng kết thúc bằng CRLF. */
export function buildIcs(schedule: StudentSchedule, slotsPerDay: number, now: Date = new Date()): string {
  const stamp = `${now.getUTCFullYear()}${pad(now.getUTCMonth() + 1)}${pad(now.getUTCDate())}T${pad(now.getUTCHours())}${pad(now.getUTCMinutes())}${pad(now.getUTCSeconds())}Z`;
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//ExamGraph//Lich thi//VI', 'CALSCALE:GREGORIAN'];
  for (const exam of schedule.exams) {
    const start = toUtcStamp(exam.date, exam.start);
    const end = toUtcStamp(exam.date, exam.end);
    if (!start || !end) continue;
    lines.push(
      'BEGIN:VEVENT',
      `UID:${exam.subject_id}-${schedule.mssv}@examgraph`,
      `DTSTAMP:${stamp}`,
      `DTSTART:${start}`,
      `DTEND:${end}`,
      `SUMMARY:${escapeText(`Thi ${exam.subject_name} (${exam.subject_id})`)}`,
    );
    if (exam.room_id) lines.push(`LOCATION:${escapeText(`Phòng ${exam.room_id}`)}`);
    lines.push(`DESCRIPTION:${escapeText(`Ca ${(exam.color_id % Math.max(slotsPerDay, 1)) + 1} - MSSV ${schedule.mssv}`)}`, 'END:VEVENT');
  }
  lines.push('END:VCALENDAR');
  return `${lines.map(foldLine).join('\r\n')}\r\n`;
}

export function downloadIcs(schedule: StudentSchedule, slotsPerDay: number): void {
  const url = URL.createObjectURL(new Blob([buildIcs(schedule, slotsPerDay)], { type: 'text/calendar;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = `lich-thi-${schedule.mssv}.ics`;
  link.click();
  URL.revokeObjectURL(url);
}

/**
 * Liên kết nhúng vào mã QR. Chỉ có khi cấu hình `VITE_PUBLIC_URL` (link web đã deploy), vì điện thoại không mở được `localhost`.
 * Đặc tả F15 còn kèm `run_id`; khi backend trả `run_id` cho lịch cá nhân thì thêm vào đây.
 */
export function qrLink(mssv: string): string | null {
  const base = (import.meta.env.VITE_PUBLIC_URL as string | undefined)?.trim();
  return base ? `${base.replace(/\/$/, '')}/timetable?mssv=${encodeURIComponent(mssv)}` : null;
}

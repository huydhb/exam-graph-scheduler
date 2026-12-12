import Alert from '../../components/ui/Alert';
import type { Conflict } from './types';
import type { Timetable } from './useTimetable';

function formatConflict(conflict: Conflict): string {
  const count = conflict.student_ids.length;
  if (count === 0) return conflict.with;
  const sample = conflict.student_ids.slice(0, 5).join(', ');
  const more = count > 5 ? `, +${count - 5} SV khác` : '';
  return `${conflict.with} (${count} SV: ${sample}${more})`;
}

/** Thông báo trên đầu lưới: lịch đang ổn, kéo đổi ca bị trùng, đã đổi ca, hoặc lỗi. */
export default function MoveBanner({ timetable }: { timetable: Timetable }) {
  const { notice, settings, schedule, slotText, currentColor } = timetable;
  if (!settings || !schedule) return null;
  const threshold = settings.max_exams_per_day;

  if (notice.kind === 'error') return <Alert tone="danger">{notice.message}</Alert>;

  if (notice.kind === 'conflict') {
    const from = currentColor(notice.subject_id);
    return <Alert tone="danger">
      <strong className="block text-sm">Không thể chuyển {notice.subject_id} sang {slotText(notice.to_color)}</strong>
      <span className="block">
        {notice.subject_id} trùng với {notice.conflicts.map(formatConflict).join('; ')}. {from !== null && `${notice.subject_id} vẫn nằm ở ${slotText(from)}.`}
      </span>
    </Alert>;
  }

  if (notice.kind === 'moved') {
    const slot = schedule.slots.find(item => item.color_id === notice.to_color);
    const text = slot ? `${slot.date.split('-').reverse().join('/')} · ${slotText(notice.to_color).split(' · ')[0]} (${slot.start}–${slot.end})` : slotText(notice.to_color);
    return <Alert tone={timetable.heavy.length > 0 ? 'warning' : 'success'}>
      <strong className="block text-sm">Đã chuyển {notice.subject_id} sang {text}</strong>
      <span className="block">0 xung đột cùng ca. Hệ thống cảnh báo khi một sinh viên có từ {threshold} môn thi trong ngày.</span>
    </Alert>;
  }

  return <Alert tone="success">
    <strong className="block text-sm">Lịch hiện tại có 0 xung đột cùng ca</strong>
    <span className="block">Kéo thẻ môn vào ô ngày và ca khác để kiểm tra trước khi đổi lịch.</span>
  </Alert>;
}

import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import type { Timetable } from './useTimetable';

const MAX_LISTED_STUDENTS = 6;

/** Thông báo trên đầu lưới: lịch đang ổn, kéo đổi ca bị trùng, đã đổi ca, hoặc lỗi. */
export default function MoveBanner({ timetable }: { timetable: Timetable }) {
  const { notice, kept, settings, schedule, slotText, currentColor, busy } = timetable;
  if (!settings || !schedule) return null;
  const threshold = settings.max_exams_per_day;

  if (notice.kind === 'error') return <Alert tone="danger">{notice.message}</Alert>;

  if (notice.kind === 'conflict') {
    const from = currentColor(notice.subject_id);
    const withs = notice.conflicts.map(conflict => conflict.with);
    const students = notice.conflicts.flatMap(conflict => conflict.student_ids);
    const listed = students.slice(0, MAX_LISTED_STUDENTS).join(', ');
    return <Alert tone="danger">
      <strong className="block text-sm">Không thể chuyển {notice.subject_id} sang {slotText(notice.to_color)}</strong>
      <span className="block">
        {notice.subject_id} trùng với {withs.join(', ')}. {from !== null && `${notice.subject_id} vẫn nằm ở ${slotText(from)}.`}
      </span>
      <span className="mt-1 block">
        {students.length} sinh viên bị trùng{listed && `: ${listed}`}{students.length > MAX_LISTED_STUDENTS && ` và ${students.length - MAX_LISTED_STUDENTS} sinh viên khác`}.
      </span>
      <span className="mt-3 flex flex-wrap gap-2">
        <Button compact onClick={timetable.undo} disabled={busy}>Hoàn tác</Button>
        <Button compact onClick={timetable.keepAnyway} disabled={busy}>Vẫn giữ</Button>
      </span>
    </Alert>;
  }

  if (notice.kind === 'moved') {
    const slot = schedule.slots.find(item => item.color_id === notice.to_color);
    const text = slot ? `${slot.date.split('-').reverse().join('/')} · ${slotText(notice.to_color).split(' · ')[0]} (${slot.start}–${slot.end})` : slotText(notice.to_color);
    const tone = kept.length > 0 ? 'danger' : timetable.heavy.length > 0 ? 'warning' : 'success';
    return <Alert tone={tone}>
      <strong className="block text-sm">{notice.forced ? `Đã giữ ${notice.subject_id} ở ${text}` : `Đã chuyển ${notice.subject_id} sang ${text}`}</strong>
      <span className="block">
        {kept.length} xung đột cùng ca. Hệ thống cảnh báo khi một sinh viên có từ {threshold} môn thi trong ngày.
      </span>
    </Alert>;
  }

  if (kept.length > 0) {
    return <Alert tone="danger">
      <strong className="block text-sm">Lịch hiện có {kept.length} cặp môn xung đột cùng ca</strong>
      <span className="block">{kept.map(item => `${item.subject_id} – ${item.with} (${item.students} sinh viên)`).join('; ')}.</span>
    </Alert>;
  }
  return <Alert tone="success">
    <strong className="block text-sm">Lịch hiện tại có 0 xung đột cùng ca</strong>
    <span className="block">Kéo thẻ môn vào ô ngày và ca khác để kiểm tra trước khi đổi lịch.</span>
  </Alert>;
}

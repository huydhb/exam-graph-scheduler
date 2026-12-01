import DataTable, { type Column } from '../../components/ui/DataTable';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import { formatDate } from '../exam-settings/calendar';
import type { HeavyStudent, Schedule } from './types';

const MAX_ROWS = 10;

interface RelatedRow { key: string; date: string; time: string; subject: string; rooms: string }

/** "Chi tiết cảnh báo thi dồn" và "Các ca liên quan": hiện sau khi đổi ca làm có sinh viên thi dồn. */
export default function HeavyStudentsPanel({ heavy, schedule, subjectNames }: {
  heavy: HeavyStudent[]; schedule: Schedule; subjectNames: Map<string, string>;
}) {
  if (heavy.length === 0) return null;
  const shown = heavy.slice(0, MAX_ROWS);
  const label = (id: string) => `${id} · ${subjectNames.get(id) ?? id}`;

  const heavyColumns: Column<HeavyStudent>[] = [
    { key: 'mssv', header: 'MSSV', cell: row => row.mssv },
    { key: 'date', header: 'Ngày', cell: row => formatDate(row.date) },
    { key: 'count', header: 'Số môn', cell: row => row.subject_ids.length },
    { key: 'subjects', header: 'Các môn trong ngày', cell: row => row.subject_ids.map(label).join(' / ') },
  ];

  const related = new Map<string, RelatedRow>();
  for (const student of shown) {
    for (const slot of schedule.slots) {
      for (const subjectId of student.subject_ids) {
        const rooms = slot.allocations.filter(item => item.subject_id === subjectId);
        if (rooms.length === 0 || related.has(`${slot.color_id}-${subjectId}`)) continue;
        related.set(`${slot.color_id}-${subjectId}`, {
          key: `${slot.color_id}-${subjectId}`, date: slot.date, time: `${slot.start}–${slot.end}`, subject: label(subjectId),
          rooms: rooms.map(item => item.room_id ?? 'Chưa có phòng').join(' · '),
        });
      }
    }
  }
  const relatedRows = [...related.values()].sort((a, b) => `${a.date}${a.time}`.localeCompare(`${b.date}${b.time}`));
  const relatedColumns: Column<RelatedRow>[] = [
    { key: 'date', header: 'Ngày', cell: row => formatDate(row.date) },
    { key: 'time', header: 'Giờ thi', cell: row => row.time },
    { key: 'subject', header: 'Môn', cell: row => row.subject },
    { key: 'rooms', header: 'Phòng', cell: row => row.rooms },
  ];

  return <>
    <Panel title="Chi tiết cảnh báo thi dồn"
      actions={<StatusBadge tone="warning">{heavy.length > shown.length ? `${shown.length} trong ${heavy.length} sinh viên` : `${shown.length} sinh viên hiển thị`}</StatusBadge>}>
      <DataTable caption="Sinh viên có nhiều môn thi trong cùng một ngày" columns={heavyColumns} rows={shown} getRowKey={row => `${row.mssv}-${row.date}`} />
    </Panel>
    <Panel title="Các ca liên quan">
      <DataTable caption="Các ca thi của những sinh viên bị cảnh báo" columns={relatedColumns} rows={relatedRows} getRowKey={row => row.key} />
    </Panel>
  </>;
}

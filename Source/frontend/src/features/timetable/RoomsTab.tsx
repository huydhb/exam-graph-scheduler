import { useState } from 'react';
import Alert from '../../components/ui/Alert';
import DataTable, { type Column } from '../../components/ui/DataTable';
import Panel from '../../components/ui/Panel';
import { SelectInput } from '../../components/ui/FormField';
import StatusBadge, { type Tone } from '../../components/ui/StatusBadge';
import { formatDate } from '../exam-settings/calendar';
import { buildRoomRows, type RoomRow, type RoomStatus } from './roomsView';
import type { Timetable } from './useTimetable';

const statusBadge: Record<RoomStatus, { tone: Tone; label: (row: RoomRow) => string }> = {
  assigned: { tone: 'success', label: () => 'Đã phân' },
  split: { tone: 'info', label: row => `Tách ${row.placements.length} phòng` },
  short: { tone: 'danger', label: () => 'Thiếu phòng' },
};

/** Tab "Phân phòng" (F05): từng môn của một ca được xếp vào phòng nào, tách phòng và thiếu phòng. */
export default function RoomsTab({ timetable, nameOf }: { timetable: Timetable; nameOf: (id: string) => string }) {
  const { schedule, settings } = timetable;
  const [selected, setSelected] = useState<number | null>(null);
  if (!schedule || !settings) return null;
  if (schedule.slots.length === 0) return <Alert tone="info">Chưa có lịch thi để phân phòng.</Alert>;

  const slot = schedule.slots.find(item => item.color_id === selected) ?? schedule.slots[0];
  const rows = buildRoomRows(slot, settings.rooms);
  const label = (colorId: number, date: string) => `${formatDate(date)} · Ca ${(colorId % settings.slots_per_day) + 1}`;
  const slotName = `Ca ${(slot.color_id % settings.slots_per_day) + 1}`;

  const shortRows = rows.filter(row => row.status === 'short');
  const splitRow = rows.find(row => row.status === 'split');

  const columns: Column<RoomRow>[] = [
    { key: 'subject', header: 'Môn thi', cell: row => `${row.subject_id} · ${nameOf(row.subject_id)}` },
    { key: 'students', header: 'Số SV', cell: row => row.students },
    { key: 'rooms', header: 'Phòng (đã xếp / sức chứa)', cell: row => row.placements.length > 0
      ? row.placements.map(place => `${place.room_id} (${place.count}/${place.capacity ?? '?'})`).join(', ') : '—' },
    { key: 'status', header: 'Trạng thái', cell: row => <StatusBadge tone={statusBadge[row.status].tone}>{statusBadge[row.status].label(row)}</StatusBadge> },
  ];

  return <Panel title="Phân phòng bằng First-Fit Decreasing" actions={
    <div className="w-48">
      <SelectInput aria-label="Chọn ca cần xem" value={slot.color_id} onChange={event => setSelected(Number(event.target.value))}>
        {schedule.slots.map(item => <option key={item.color_id} value={item.color_id}>{label(item.color_id, item.date)}</option>)}
      </SelectInput>
    </div>}>
    <DataTable caption={`Phân phòng ${slotName}`} columns={columns} rows={rows} getRowKey={row => row.subject_id} />
    <div className="mt-4">
      {shortRows.length > 0
        ? <Alert tone="danger">
          <strong className="block text-sm">Thiếu phòng cho {shortRows.map(row => row.subject_id).join(', ')}</strong>
          {shortRows.map(row => `${row.missing} sinh viên chưa có phòng trong ${slotName}`).join('; ')}. Thêm phòng đủ sức chứa hoặc điều chỉnh ca.
        </Alert>
        : splitRow && <Alert tone="info">
          <strong className="block text-sm">{splitRow.subject_id} được bố trí ở {splitRow.placements.length === 2 ? 'hai' : splitRow.placements.length} phòng cùng ca</strong>
          {splitRow.placements.map(place => `${place.room_id} nhận ${place.count} sinh viên`).join(' và ')}. Mỗi sinh viên được gán một phòng.
        </Alert>}
    </div>
  </Panel>;
}

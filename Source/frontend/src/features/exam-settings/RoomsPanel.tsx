import { Plus, Trash2 } from 'lucide-react';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import DataTable, { type Column } from '../../components/ui/DataTable';
import Panel from '../../components/ui/Panel';
import { CellInput } from './CellInput';
import type { ExamSettings, RoomConfig } from './types';
import type { SettingsValidation } from './validation';

interface RoomRow { index: number; room: RoomConfig; issue: string | null }

/** Khối "Phòng thi": thêm, sửa, xóa phòng và sức chứa. */
export default function RoomsPanel({ savedCount, settings, validation, onChange }: {
  settings: ExamSettings; validation: SettingsValidation; onChange: (next: ExamSettings) => void;
  /** Số dòng đã lưu; chỉ dòng thêm sau đó mới có nút xóa, để bảng lúc bình thường giống thiết kế. */
  savedCount: number;
}) {
  const setRoom = (index: number, patch: Partial<RoomConfig>) =>
    onChange({ ...settings, rooms: settings.rooms.map((room, i) => (i === index ? { ...room, ...patch } : room)) });
  const addRoom = () => onChange({ ...settings, rooms: [...settings.rooms, { room_id: '', capacity: 60 }] });
  const removeRoom = (index: number) => onChange({ ...settings, rooms: settings.rooms.filter((_, i) => i !== index) });

  const rows: RoomRow[] = settings.rooms.map((room, index) => ({ index, room, issue: validation.roomIssues[index] }));
  const columns: Column<RoomRow>[] = [
    { key: 'id', header: 'Mã phòng', cell: row => <CellInput aria-label={`Mã phòng dòng ${row.index + 1}`} value={row.room.room_id} invalid={row.issue !== null}
      onChange={event => setRoom(row.index, { room_id: event.target.value })} /> },
    { key: 'capacity', header: 'Sức chứa', cell: row => <CellInput type="number" min={1} aria-label={`Sức chứa dòng ${row.index + 1}`} value={Number.isNaN(row.room.capacity) ? '' : row.room.capacity}
      invalid={row.issue !== null} onChange={event => setRoom(row.index, { capacity: event.target.valueAsNumber })} /> },
    { key: 'remove', header: '', className: 'w-10',
      cell: row => row.index >= savedCount && <button type="button" aria-label={`Xóa phòng dòng ${row.index + 1}`} onClick={() => removeRoom(row.index)}
        className="grid size-8 place-items-center rounded-md text-ink-subtle transition-colors hover:bg-danger-soft hover:text-danger"><Trash2 size={15} aria-hidden="true" /></button> },
  ];

  const visibleColumns = settings.rooms.length > savedCount ? columns : columns.filter(column => column.key !== 'remove');
  const issues = validation.roomIssues.filter((issue): issue is string => issue !== null);
  return <Panel title="Phòng thi" actions={<Button compact onClick={addRoom}><Plus size={14} aria-hidden="true" />Thêm phòng</Button>}>
    <DataTable caption="Danh sách phòng thi và sức chứa" columns={visibleColumns} rows={rows} getRowKey={row => String(row.index)} />
    {issues.length > 0 && <div className="mt-3"><Alert tone="danger">{issues.map(issue => <p key={issue}>{issue}</p>)}</Alert></div>}
    <p className="mt-4 text-[13px] text-ink-subtle">Mỗi sinh viên được gán một phòng trong ca của môn thi.</p>
  </Panel>;
}

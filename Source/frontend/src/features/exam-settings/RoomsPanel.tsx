import { Plus, Trash2, Upload } from 'lucide-react';
import { useRef, useState } from 'react';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import DataTable, { type Column } from '../../components/ui/DataTable';
import Panel from '../../components/ui/Panel';
import { CellInput } from './CellInput';
import { parseRoomsCsv } from './roomsCsv';
import type { ExamSettings, RoomConfig } from './types';
import type { SettingsValidation } from './validation';

interface RoomRow { index: number; room: RoomConfig; issue: string | null }

/** Khối "Phòng thi": thêm, sửa, xóa phòng và sức chứa. */
export default function RoomsPanel({ settings, validation, onChange }: {
  settings: ExamSettings; validation: SettingsValidation; onChange: (next: ExamSettings) => void;
}) {
  const setRoom = (index: number, patch: Partial<RoomConfig>) =>
    onChange({ ...settings, rooms: settings.rooms.map((room, i) => (i === index ? { ...room, ...patch } : room)) });
  const addRoom = () => onChange({ ...settings, rooms: [...settings.rooms, { room_id: '', capacity: 60 }] });
  const fileInput = useRef<HTMLInputElement>(null);
  const [importError, setImportError] = useState<string | null>(null);

  async function importRooms(file: File) {
    try {
      if (!/\.csv$/i.test(file.name)) throw new Error('Hiện chỉ đọc được tệp .csv ở trình duyệt.');
      onChange({ ...settings, rooms: parseRoomsCsv(await file.text()) });
      setImportError(null);
    } catch (reason) {
      setImportError(reason instanceof Error ? reason.message : 'Không đọc được tệp phòng.');
    }
  }
  const removeRoom = (index: number) => onChange({ ...settings, rooms: settings.rooms.filter((_, i) => i !== index) });

  const rows: RoomRow[] = settings.rooms.map((room, index) => ({ index, room, issue: validation.roomIssues[index] }));
  const columns: Column<RoomRow>[] = [
    { key: 'id', header: 'Mã phòng', cell: row => <CellInput aria-label={`Mã phòng dòng ${row.index + 1}`} value={row.room.room_id} invalid={row.issue !== null}
      onChange={event => setRoom(row.index, { room_id: event.target.value })} /> },
    { key: 'capacity', header: 'Sức chứa', cell: row => <CellInput type="number" min={1} aria-label={`Sức chứa dòng ${row.index + 1}`} value={Number.isNaN(row.room.capacity) ? '' : row.room.capacity}
      invalid={row.issue !== null} onChange={event => setRoom(row.index, { capacity: event.target.valueAsNumber })} /> },
    { key: 'building', header: 'Tòa nhà', cell: row => <CellInput aria-label={`Tòa nhà dòng ${row.index + 1}`} value={row.room.building ?? ''}
      onChange={event => setRoom(row.index, { building: event.target.value })} /> },
    { key: 'active', header: 'Dùng', className: 'w-14', cell: row => <input type="checkbox" className="size-4 accent-primary" aria-label={`Dùng phòng dòng ${row.index + 1}`}
      checked={row.room.active !== false} onChange={event => setRoom(row.index, { active: event.target.checked })} /> },
    { key: 'remove', header: '', className: 'w-10',
      cell: row => <button type="button" aria-label={`Xóa phòng dòng ${row.index + 1}`} onClick={() => removeRoom(row.index)}
        className="grid size-8 place-items-center rounded-md text-ink-subtle transition-colors hover:bg-danger-soft hover:text-danger"><Trash2 size={15} aria-hidden="true" /></button> },
  ];

  const issues = validation.roomIssues.filter((issue): issue is string => issue !== null);
  return <Panel title="Phòng thi" actions={<div className="flex flex-wrap gap-2">
    <Button compact onClick={() => fileInput.current?.click()}><Upload size={14} aria-hidden="true" />Nhập từ file</Button>
    <Button compact onClick={addRoom}><Plus size={14} aria-hidden="true" />Thêm phòng</Button>
  </div>}>
    <input ref={fileInput} type="file" accept=".csv" className="sr-only" tabIndex={-1} aria-label="Tệp danh sách phòng"
      onChange={event => { const file = event.target.files?.[0]; if (file) void importRooms(file); event.target.value = ''; }} />
    {importError && <div className="mb-3"><Alert tone="danger">{importError}</Alert></div>}
    <DataTable caption="Danh sách phòng thi và sức chứa" columns={columns} rows={rows} getRowKey={row => String(row.index)} />
    {issues.length > 0 && <div className="mt-3"><Alert tone="danger">{issues.map(issue => <p key={issue}>{issue}</p>)}</Alert></div>}
    <p className="mt-4 text-[13px] text-ink-subtle">Mỗi sinh viên được gán một phòng trong ca của môn thi.</p>
  </Panel>;
}

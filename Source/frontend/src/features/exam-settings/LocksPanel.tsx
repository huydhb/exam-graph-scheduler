import { Plus, Trash2 } from 'lucide-react';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import DataTable, { type Column } from '../../components/ui/DataTable';
import Panel from '../../components/ui/Panel';
import { CellSelect } from './CellInput';
import { examDate, formatDate } from './calendar';
import type { ExamSettings, FixedAssignment, SubjectOption } from './types';
import type { SettingsValidation } from './validation';

interface LockRow { index: number; lock: FixedAssignment; issue: string | null }

/**
 * Khối "Khóa môn vào ca cố định". `color_id` là số thứ tự ca trong cả kỳ thi,
 * nên mỗi dòng chọn Ngày + Ca trong ngày rồi quy đổi: `color_id = ngày * số_ca_mỗi_ngày + ca`.
 */
export default function LocksPanel({ savedCount, settings, subjects, validation, onChange }: {
  settings: ExamSettings; subjects: SubjectOption[]; validation: SettingsValidation; onChange: (next: ExamSettings) => void;
  /** Số dòng đã lưu; chỉ dòng thêm sau đó mới có nút xóa, để bảng lúc bình thường giống thiết kế. */
  savedCount: number;
}) {
  const perDay = Math.max(settings.slots_per_day, 1);
  const dayCount = Math.max(Math.ceil((Number.isFinite(settings.max_slots) ? settings.max_slots : 1) / perDay), 1);
  const dateOptions = Array.from({ length: dayCount }, (_, day) => ({ day, label: formatDate(examDate(settings.start_date, settings.days_off, day)) }));

  const setLock = (index: number, patch: Partial<FixedAssignment>) =>
    onChange({ ...settings, fixed_assignments: settings.fixed_assignments.map((lock, i) => (i === index ? { ...lock, ...patch } : lock)) });
  const addLock = () => onChange({ ...settings, fixed_assignments: [...settings.fixed_assignments, { subject_id: '', color_id: 0 }] });
  const removeLock = (index: number) => onChange({ ...settings, fixed_assignments: settings.fixed_assignments.filter((_, i) => i !== index) });

  const rows: LockRow[] = settings.fixed_assignments.map((lock, index) => ({ index, lock, issue: validation.lockIssues[index] }));
  const columns: Column<LockRow>[] = [
    { key: 'subject', header: 'Môn thi', cell: row => <CellSelect aria-label={`Môn thi dòng ${row.index + 1}`} value={row.lock.subject_id} invalid={row.issue !== null}
      onChange={event => setLock(row.index, { subject_id: event.target.value })}>
      <option value="">Chọn môn…</option>
      {subjects.map(subject => <option key={subject.subject_id} value={subject.subject_id}>{subject.subject_id} · {subject.subject_name}</option>)}
    </CellSelect> },
    { key: 'date', header: 'Ngày', cell: row => {
      const day = Math.floor(row.lock.color_id / perDay);
      return <CellSelect aria-label={`Ngày thi dòng ${row.index + 1}`} value={day} invalid={row.issue !== null}
        onChange={event => setLock(row.index, { color_id: Number(event.target.value) * perDay + (row.lock.color_id % perDay) })}>
        {dateOptions.map(option => <option key={option.day} value={option.day}>{option.label}</option>)}
        {day >= dateOptions.length && <option value={day}>Ngoài phạm vi K</option>}
      </CellSelect>;
    } },
    { key: 'slot', header: 'Ca trong ngày', cell: row => <CellSelect aria-label={`Ca trong ngày dòng ${row.index + 1}`} value={row.lock.color_id % perDay} invalid={row.issue !== null}
      onChange={event => setLock(row.index, { color_id: Math.floor(row.lock.color_id / perDay) * perDay + Number(event.target.value) })}>
      {Array.from({ length: perDay }, (_, slot) => <option key={slot} value={slot}>Ca {slot + 1}</option>)}
    </CellSelect> },
    { key: 'remove', header: '', className: 'w-10',
      cell: row => row.index >= savedCount && <button type="button" aria-label={`Xóa khóa ca dòng ${row.index + 1}`} onClick={() => removeLock(row.index)}
        className="grid size-8 place-items-center rounded-md text-ink-subtle transition-colors hover:bg-danger-soft hover:text-danger"><Trash2 size={15} aria-hidden="true" /></button> },
  ];

  const visibleColumns = settings.fixed_assignments.length > savedCount ? columns : columns.filter(column => column.key !== 'remove');
  const issues = validation.lockIssues.filter((issue): issue is string => issue !== null);
  return <Panel title="Khóa môn vào ca cố định" actions={<Button compact onClick={addLock}><Plus size={14} aria-hidden="true" />Thêm khóa</Button>}>
    {rows.length > 0
      ? <DataTable caption="Các môn bị khóa vào ca cố định" columns={visibleColumns} rows={rows} getRowKey={row => String(row.index)} />
      : <p className="text-[13px] text-ink-subtle">Chưa khóa môn nào; thuật toán được tự do xếp mọi môn.</p>}
    {issues.length > 0 && <div className="mt-3"><Alert tone="danger">{issues.map(issue => <p key={issue}>{issue}</p>)}</Alert></div>}
  </Panel>;
}

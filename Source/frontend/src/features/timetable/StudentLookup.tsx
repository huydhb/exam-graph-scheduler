import { Search } from 'lucide-react';
import { useState, type FormEvent } from 'react';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import DataTable, { type Column } from '../../components/ui/DataTable';
import { FormField, TextInput } from '../../components/ui/FormField';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import { formatDate } from '../exam-settings/calendar';
import { fetchStudentSchedule } from './api';
import type { StudentExam, StudentSchedule } from './types';

const columns: Column<StudentExam>[] = [
  { key: 'date', header: 'Ngày thi', cell: row => formatDate(row.date) },
  { key: 'time', header: 'Giờ thi', cell: row => `${row.start}–${row.end}` },
  { key: 'subject', header: 'Môn thi', cell: row => `${row.subject_id} · ${row.subject_name}` },
  { key: 'room', header: 'Phòng', cell: row => row.room_id ?? <StatusBadge tone="warning">Chưa có phòng</StatusBadge> },
];

/** Tab "Lịch cá nhân": tra cứu môn, phòng và giờ thi của một sinh viên theo MSSV. */
export default function StudentLookup() {
  const [mssv, setMssv] = useState('');
  const [result, setResult] = useState<StudentSchedule | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function search(event: FormEvent) {
    event.preventDefault();
    const id = mssv.trim();
    if (!id) { setError('Nhập mã số sinh viên cần tra cứu.'); setResult(null); return; }
    setBusy(true);
    setError(null);
    try {
      setResult(await fetchStudentSchedule(id));
    } catch (reason) {
      setResult(null);
      setError(reason instanceof Error ? reason.message : 'Không tra cứu được.');
    } finally {
      setBusy(false);
    }
  }

  return <div className="grid gap-5">
    <Panel title="Tra cứu theo mã số sinh viên">
      <form onSubmit={search} className="flex flex-wrap items-end gap-3">
        <div className="w-full max-w-[220px]">
          <FormField label="MSSV">{id => <TextInput id={id} value={mssv} inputMode="numeric" autoComplete="off" placeholder="Ví dụ: 5210100001"
            onChange={event => setMssv(event.target.value)} />}</FormField>
        </div>
        <Button variant="primary" type="submit" disabled={busy}><Search size={15} aria-hidden="true" />{busy ? 'Đang tra…' : 'Tra cứu'}</Button>
      </form>
      {error && <div className="mt-4"><Alert tone="danger">{error}</Alert></div>}
    </Panel>
    {result && <Panel title={`Lịch thi của MSSV ${result.mssv}`}>
      {result.full_name && <p className="-mt-2 mb-4 text-[13px] text-ink-muted">{result.full_name}</p>}
      <DataTable caption={`Lịch thi của sinh viên ${result.mssv}`} columns={columns} rows={result.exams} getRowKey={row => row.subject_id} />
    </Panel>}
  </div>;
}

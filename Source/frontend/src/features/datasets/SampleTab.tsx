import { useEffect, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import { activateDataset, fetchSamples } from './api';
import type { SampleDataset } from './types';

const shortName = (sample: SampleDataset) => sample.name.replace(/^Bộ /, '');

/** Tab "Bộ dữ liệu" (F10): chọn một trong 4 bộ cố định rồi nạp làm bộ hiện hành. */
export default function SampleTab() {
  const { dataset, setDataset } = useActiveDataset();
  const [samples, setSamples] = useState<SampleDataset[] | null>(null);
  const [selectedId, setSelectedId] = useState(dataset.id);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ tone: 'success' | 'danger'; text: string } | null>(null);

  useEffect(() => {
    setSelectedId(dataset.id);
  }, [dataset.id]);

  useEffect(() => {
    let cancelled = false;
    fetchSamples()
      .then(list => { if (!cancelled) setSamples(list); })
      .catch(reason => { if (!cancelled) setLoadError(reason instanceof Error ? reason.message : 'Không tải được danh sách bộ dữ liệu.'); });
    return () => { cancelled = true; };
  }, []);

  const selected = samples?.find(sample => sample.dataset_id === selectedId) ?? samples?.[0];

  async function load() {
    if (!selected) return;
    setBusy(true);
    setMessage(null);
    try {
      await activateDataset(selected.dataset_id);
      setDataset({ id: selected.dataset_id, name: selected.name, subjects: selected.subjects, students: selected.students, rooms: selected.rooms ?? dataset.rooms });
      setMessage({ tone: 'success', text: `Đã nạp ${selected.name} làm bộ dữ liệu hiện hành.` });
    } catch (reason) {
      setMessage({ tone: 'danger', text: reason instanceof Error ? reason.message : 'Không thể nạp bộ dữ liệu.' });
    } finally {
      setBusy(false);
    }
  }

  return <Panel title="Bộ dữ liệu">
    {loadError && <Alert tone="danger">{loadError}</Alert>}
    {!samples && !loadError && <p role="status" className="text-sm text-ink-muted">Đang tải danh sách bộ dữ liệu…</p>}
    {samples && selected && <>
      <div role="radiogroup" aria-label="Chọn bộ dữ liệu" className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {samples.map(sample => {
          const checked = sample.dataset_id === selected.dataset_id;
          return <button key={sample.dataset_id} type="button" role="radio" aria-checked={checked}
            onClick={() => { setSelectedId(sample.dataset_id); setMessage(null); }}
            className={`rounded-lg border p-4 text-left transition-colors ${checked ? 'border-primary bg-primary-soft' : 'border-line bg-white hover:bg-canvas'}`}>
            <strong className="block text-sm font-semibold text-ink">{sample.name}</strong>
            <span className="mt-1 block text-[13px] text-ink-muted">{sample.description ?? `${sample.subjects} môn · ${sample.students.toLocaleString('vi-VN')} sinh viên · ${sample.edges.toLocaleString('vi-VN')} cạnh`}</span>
          </button>;
        })}
      </div>
      <div className="mt-4 flex flex-wrap items-center gap-3">
        <Button variant="primary" onClick={load} disabled={busy}>{busy ? 'Đang nạp…' : `Nạp bộ ${shortName(selected)}`}</Button>
        <StatusBadge tone="info">Đang chọn bộ {shortName(selected)}</StatusBadge>
      </div>
      {message && <div className="mt-4"><Alert tone={message.tone}>{message.text}</Alert></div>}
    </>}
  </Panel>;
}

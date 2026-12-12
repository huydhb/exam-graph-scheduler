import { Play } from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { FormField, TextInput } from '../../components/ui/FormField';
import KeyValueList from '../../components/ui/KeyValueList';
import Panel from '../../components/ui/Panel';
import { fetchRandomOrders, MAX_RUNS } from './api';
import HistogramChart, { type HistogramBin } from './HistogramChart';
import type { RandomOrdersResponse } from './types';

/** Tab "Thứ tự ngẫu nhiên" (F14): phân bố số ca khi tô tham lam theo nhiều thứ tự đỉnh ngẫu nhiên. */
export default function RandomOrdersTab() {
  const { dataset, ready: datasetReady } = useActiveDataset();
  const [runs, setRuns] = useState(100);
  const [seed, setSeed] = useState(42);
  const [data, setData] = useState<RandomOrdersResponse | null>(null);
  const [total, setTotal] = useState(100);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const latest = useRef(0);

  const runsValid = Number.isInteger(runs) && runs >= 1 && runs <= MAX_RUNS;
  const seedValid = Number.isInteger(seed);

  const run = useCallback(async (count: number, seedValue: number) => {
    if (!datasetReady) return;
    const request = ++latest.current;
    setBusy(true);
    setError(null);
    try {
      const result = await fetchRandomOrders(dataset.id, count, seedValue);
      if (request === latest.current) {
        setData(result);
        setTotal(count);
      }
    } catch (reason) {
      if (request === latest.current) setError(reason instanceof Error ? reason.message : 'Không chạy được thử nghiệm.');
    } finally {
      if (request === latest.current) setBusy(false);
    }
  }, [dataset.id, datasetReady]);

  // Chạy với giá trị mặc định khi mở tab và khi đổi bộ dữ liệu.
  useEffect(() => { void run(100, 42); }, [run]);

  const bins = useMemo<HistogramBin[]>(() => {
    if (!data) return [];
    const colors = [...Object.keys(data.histogram).map(Number), data.dsatur_colors, data.welsh_powell_colors];
    const low = Math.min(...colors);
    const high = Math.max(...colors);
    return Array.from({ length: high - low + 1 }, (_, i) => {
      const value = low + i;
      return { colors: value, count: data.histogram[String(value)] ?? 0,
        marker: value === data.dsatur_colors ? 'dsatur' : value === data.welsh_powell_colors ? 'welsh_powell' : undefined };
    });
  }, [data]);

  return <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_340px]">
    <Panel title={`Phân bố số ca qua ${total} lượt`}>
      <p className="-mt-2 mb-3 text-[13px] text-ink-muted">Trục ngang là số ca. Nhãn trên mỗi cột là số lần xuất hiện.</p>
      {error && <Alert tone="danger">{error}</Alert>}
      {!data && !error && <p role="status" className="text-sm text-ink-muted">Đang chạy thử nghiệm…</p>}
      {data && <HistogramChart bins={bins} summary={`Phân bố số ca qua ${total} thứ tự ngẫu nhiên, từ ${data.best} đến ${data.worst} ca. DSATUR dùng ${data.dsatur_colors} ca, Welsh–Powell dùng ${data.welsh_powell_colors} ca.`} />}
    </Panel>
    <Panel title="Thông số thử nghiệm">
      <form onSubmit={event => { event.preventDefault(); if (runsValid && seedValid) void run(runs, seed); }} className="grid gap-4">
        <div className="grid grid-cols-2 gap-3">
          <FormField label="Số lượt">{id => <TextInput id={id} type="number" min={1} max={MAX_RUNS} value={Number.isNaN(runs) ? '' : runs}
            aria-invalid={!runsValid || undefined} onChange={event => setRuns(event.target.valueAsNumber)} />}</FormField>
          <FormField label="Seed">{id => <TextInput id={id} type="number" value={Number.isNaN(seed) ? '' : seed}
            aria-invalid={!seedValid || undefined} onChange={event => setSeed(event.target.valueAsNumber)} />}</FormField>
        </div>
        {!runsValid && <Alert tone="danger">Số lượt phải là số nguyên từ 1 đến {MAX_RUNS}.</Alert>}
        <div><Button variant="primary" type="submit" disabled={busy || !datasetReady || !runsValid || !seedValid}><Play size={14} aria-hidden="true" />{busy ? 'Đang chạy…' : 'Chạy lại'}</Button></div>
      </form>
      {data && <div className="mt-4"><KeyValueList items={[
        { label: 'Ít ca nhất', value: data.best },
        { label: 'Nhiều ca nhất', value: data.worst },
        { label: 'Tổng số lượt', value: total },
      ]} /></div>}
    </Panel>
  </div>;
}

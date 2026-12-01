import { Play } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import Tabs from '../../components/ui/Tabs';
import { runBenchmark } from './api';
import ResultsTab from './ResultsTab';
import type { BenchmarkResponse } from './types';

const tabs = [{ id: 'results', label: 'Kết quả thuật toán' }, { id: 'orders', label: 'Thứ tự ngẫu nhiên' }];

export default function BenchmarkPage() {
  const { dataset } = useActiveDataset();
  const [tab, setTab] = useState('results');
  const [data, setData] = useState<BenchmarkResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const run = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      setData(await runBenchmark(dataset.id));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Không chạy được so sánh.');
    } finally {
      setBusy(false);
    }
  }, [dataset.id]);

  // Chạy ngay khi mở trang và mỗi khi đổi bộ dữ liệu.
  useEffect(() => { void run(); }, [run]);

  const trap = dataset.id === 'counterexample';
  const description = tab === 'orders' ? 'Xem số ca thay đổi thế nào khi xáo trộn thứ tự tô đỉnh.'
    : trap ? 'Bộ Bẫy cho thấy thứ tự chọn đỉnh có thể làm tăng số ca.' : 'Đặt DSATUR và Welsh–Powell cạnh nhau trên cùng bộ dữ liệu.';

  return <>
    <PageHeader title="So sánh thuật toán" description={description}
      actions={<Button variant="primary" onClick={run} disabled={busy}><Play size={14} aria-hidden="true" />{busy ? 'Đang chạy…' : 'Chạy so sánh'}</Button>} />
    <Tabs label="Nội dung so sánh" tabs={tabs} value={tab} onChange={setTab} />
    <div id="panel-results" role="tabpanel" aria-labelledby="tab-results" hidden={tab !== 'results'}>
      {error && <Alert tone="danger">{error}</Alert>}
      {!data && !error && <p role="status" className="text-sm text-ink-muted">Đang chạy so sánh…</p>}
      {data && <ResultsTab data={data} />}
    </div>
    <div id="panel-orders" role="tabpanel" aria-labelledby="tab-orders" hidden={tab !== 'orders'}>
      <Panel title="Thứ tự ngẫu nhiên"><p className="text-sm text-ink-muted">Biểu đồ phân bố số ca qua nhiều thứ tự sẽ được bổ sung ở bước tiếp theo.</p></Panel>
    </div>
  </>;
}

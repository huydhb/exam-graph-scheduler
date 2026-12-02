import Alert from '../../components/ui/Alert';
import DataTable, { type Column } from '../../components/ui/DataTable';
import Panel from '../../components/ui/Panel';
import ColorsChart from './ColorsChart';
import type { BenchmarkResponse } from './types';

const number = (value: number, digits = 2) => value.toLocaleString('vi-VN', { maximumFractionDigits: digits });

interface MetricRow { label: string; dsatur: string; welshPowell: string }

const reasons = {
  default: [
    { title: 'Vét cạn hoặc quay lui', text: 'Có thể chứng minh số ca tối thiểu, nhưng chi phí tìm kiếm tăng nhanh theo số môn.' },
    { title: 'Tô tham lam theo thứ tự nhập', text: 'Dễ triển khai. Đổi thứ tự xét đỉnh có thể làm đổi số ca dùng.' },
  ],
  trap: [
    { title: 'Quay lui', text: 'Có thể chứng minh tối ưu, nhưng tốn chi phí tìm kiếm trên đồ thị lớn.' },
    { title: 'Tô tham lam', text: 'Số ca phụ thuộc vào thứ tự xét đỉnh.' },
  ],
};

/** Tab "Kết quả thuật toán" (F08): biểu đồ số ca, bảng chỉ số và phần "Vì sao không chọn cách khác?". */
export default function ResultsTab({ data }: { data: BenchmarkResponse }) {
  const dsatur = data.results.find(item => item.algorithm === 'dsatur');
  const welshPowell = data.results.find(item => item.algorithm === 'welsh_powell');
  if (!dsatur || !welshPowell) return <Alert tone="danger">Kết quả so sánh thiếu một trong hai thuật toán.</Alert>;

  const isTrap = data.dataset.id === 'counterexample';
  const both = (label: string, value: (item: typeof welshPowell) => string): MetricRow => ({ label, dsatur: value(dsatur!), welshPowell: value(welshPowell!) });
  const colorsRow = both('Số ca', item => String(item!.colors_used));
  const timeRow = both('Thời gian chạy', item => `${number(item!.execution_time_ms)} ms`);
  const densityRow = both('Mật độ đồ thị', () => `${number(data.dataset.density * 100, 1)}%`);
  // Bộ Bẫy hiện cận dưới để thấy thuật toán nào tối ưu; các bộ khác hiện lượt dùng phòng.
  const rows: MetricRow[] = isTrap
    ? [colorsRow, both('Cận dưới từ clique', () => String(data.lower_bound ?? '—')), timeRow, densityRow]
    : [colorsRow, timeRow, both('Lượt sử dụng phòng', item => String(item!.total_allocations)), densityRow];
  const columns: Column<MetricRow>[] = [
    { key: 'label', header: 'Chỉ số', cell: row => row.label },
    { key: 'dsatur', header: 'DSATUR', cell: row => row.dsatur },
    { key: 'wp', header: 'Welsh–Powell', cell: row => row.welshPowell },
  ];
  const bars = [
    { label: 'DSATUR', value: dsatur.colors_used, color: 'var(--color-primary)' },
    { label: 'Welsh–Powell', value: welshPowell.colors_used, color: 'var(--color-primary)' },
  ];

  return <div className="grid gap-5">
    <div className="grid items-start gap-5 lg:grid-cols-2">
      <Panel title="Số ca thuật toán dùng">
        <ColorsChart bars={bars} summary={`DSATUR dùng ${dsatur.colors_used} ca, Welsh–Powell dùng ${welshPowell.colors_used} ca.`} />
      </Panel>
      <Panel title={isTrap ? 'Kết quả bộ Bẫy' : 'Chỉ số trên cùng bộ dữ liệu'}>
        <DataTable caption="So sánh các chỉ số của hai thuật toán" columns={columns} rows={rows} getRowKey={row => row.label} />
        {isTrap
          ? <div className="mt-4"><Alert tone="info">Bộ Crown {data.dataset.vertices} đỉnh có {data.dataset.edges} cạnh, với thứ tự đầu vào A1, B1, A2, B2, A3, B3, A4, B4.</Alert></div>
          : <p className="mt-4 text-[13px] text-ink-subtle">Thời gian chạy chỉ tính bước tô màu.</p>}
      </Panel>
    </div>
    <Panel title="Vì sao không chọn cách khác?">
      <div className="grid gap-3 md:grid-cols-2">
        {reasons[isTrap ? 'trap' : 'default'].map(reason => <div key={reason.title} className="rounded-lg border border-line bg-white p-4">
          <strong className="block text-sm font-semibold text-ink">{reason.title}</strong>
          <span className="mt-1 block text-[13px] text-ink-muted">{reason.text}</span>
        </div>)}
      </div>
    </Panel>
  </div>;
}

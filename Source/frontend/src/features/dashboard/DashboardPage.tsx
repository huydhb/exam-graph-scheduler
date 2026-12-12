import { BookOpen, CalendarDays, Network, Users, type LucideIcon } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import PageHeader from '../../components/layout/PageHeader';
import Alert from '../../components/ui/Alert';
import { ButtonLink } from '../../components/ui/Button';
import KeyValueList from '../../components/ui/KeyValueList';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import { fetchOverview } from './api';
import MiniGraph from './MiniGraph';
import type { Overview } from './types';

const algorithmNames = { dsatur: 'DSATUR', welsh_powell: 'Welsh–Powell', manual: 'Tự xếp lịch' } as const;

const steps = [
  { title: 'Chuẩn bị dữ liệu', text: 'Nhập danh sách đăng ký thi và phòng thi.' },
  { title: 'Dựng đồ thị', text: 'Nối hai môn có ít nhất một sinh viên chung.' },
  { title: 'Tô màu', text: 'Dùng DSATUR hoặc Welsh–Powell để phân ca.' },
  { title: 'Xem lịch thi', text: 'Phân phòng, tra cứu sinh viên và xuất lịch.' },
];

function StatCard({ icon: Icon, value, label }: { icon: LucideIcon; value: string | number; label: string }) {
  return <div className="flex items-center gap-3 rounded-panel border border-line bg-white p-4">
    <span className="grid size-10 shrink-0 place-items-center rounded-lg bg-primary-soft text-primary"><Icon size={20} aria-hidden="true" /></span>
    <div className="min-w-0">
      <strong className="block text-2xl font-bold leading-tight tracking-tight text-ink">{value}</strong>
      <span className="text-[13px] text-ink-subtle">{label}</span>
    </div>
  </div>;
}

export default function DashboardPage() {
  const { dataset, ready: datasetReady } = useActiveDataset();
  const [overview, setOverview] = useState<Overview | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!datasetReady) return;
    let cancelled = false;
    setOverview(null);
    setError(null);
    fetchOverview(dataset.id)
      .then(data => { if (!cancelled) setOverview(data); })
      .catch(reason => { if (!cancelled) setError(reason instanceof Error ? reason.message : 'Không tải được số liệu tổng quan.'); });
    return () => { cancelled = true; };
  }, [dataset.id, datasetReady]);

  return <>
    <PageHeader title="Tổng quan kỳ thi" description="Xếp lịch thi tập trung bằng thuật toán tô màu đồ thị." />
    {error && <Alert tone="danger">{error}</Alert>}
    {!overview && !error && <p role="status" className="text-sm text-ink-muted">Đang tải số liệu…</p>}
    {overview && <div className="grid gap-5">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard icon={BookOpen} value={overview.subjects} label="Môn thi" />
        <StatCard icon={Users} value={dataset.students.toLocaleString('vi-VN')} label="Sinh viên" />
        <StatCard icon={CalendarDays} value={overview.colors_used ?? 'Chưa tính'} label="Ca thuật toán dùng" />
        <StatCard icon={Network} value={overview.edges} label="Cạnh xung đột" />
      </div>

      <Panel title="Quy trình xếp lịch thi">
        <ol className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {steps.map((step, index) => <li key={step.title} className="border-t-2 border-line pt-4">
            <span className="mb-2 grid size-7 place-items-center rounded-full bg-primary-soft text-xs font-bold text-primary-strong">{index + 1}</span>
            <strong className="block text-sm font-semibold text-ink">{step.title}</strong>
            <span className="text-[13px] text-ink-muted">{step.text}</span>
          </li>)}
        </ol>
      </Panel>

      <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_340px]">
        <Panel title="Đồ thị xung đột" actions={<StatusBadge tone="info">{dataset.name}</StatusBadge>}>
          <MiniGraph nodes={overview.nodes} edges={overview.edge_list} />
        </Panel>
        <Panel title="Kết quả của bộ dữ liệu" className="bg-primary-soft/40">
          <KeyValueList items={[
            { label: 'Thành phần liên thông', value: overview.components },
            { label: 'Thuật toán', value: overview.algorithm ? algorithmNames[overview.algorithm] : '—' },
            { label: 'Số ca thuật toán dùng', value: overview.colors_used ?? '—' },
          ]} />
          <div className="mt-4"><ButtonLink to="/graph" variant="primary"><CalendarDays size={15} aria-hidden="true" />Bắt đầu xếp lịch</ButtonLink></div>
        </Panel>
      </div>
    </div>}
  </>;
}

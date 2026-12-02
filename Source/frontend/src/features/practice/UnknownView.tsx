import { Check, Lightbulb } from 'lucide-react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import KeyValueList from '../../components/ui/KeyValueList';
import Panel from '../../components/ui/Panel';
import type { Practice } from './usePractice';

/**
 * Màn "Chưa kết luận": bộ kiểm tra dừng trước khi tìm được lịch hợp lệ hoặc chứng minh là không thể.
 * Hiện tóm tắt bài toán đang xét thay cho bảng xếp ca.
 */
export default function UnknownView({ practice, reason, lowerBound }: { practice: Practice; reason: string; lowerBound: number | null }) {
  const { dataset } = useActiveDataset();
  return <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
    <Panel title="Bài toán đang xét">
      <KeyValueList items={[
        { label: 'Bộ dữ liệu', value: dataset.name },
        { label: 'Số môn', value: dataset.subjects },
        { label: 'Giới hạn', value: `${practice.k} ca` },
        { label: 'Số môn đã xếp', value: Object.keys(practice.assignment).length },
        { label: 'Cận dưới đã tìm được', value: lowerBound === null ? '—' : `${lowerBound} ca` },
      ]} />
      <div className="mt-4 flex flex-wrap gap-2">
        <Button onClick={practice.hint} disabled={practice.busy}><Lightbulb size={15} aria-hidden="true" />Gợi ý</Button>
        <Button variant="primary" onClick={practice.check} disabled={practice.busy}><Check size={15} aria-hidden="true" />Kiểm tra</Button>
        <Button onClick={practice.closePanel}>Quay lại bảng xếp ca</Button>
      </div>
    </Panel>
    <Panel title="Kết quả kiểm tra">
      <Alert tone="warning"><strong className="block text-sm">Chưa kết luận · K = {practice.k}</strong>{reason}</Alert>
      <p className="mt-4 text-[13px] text-ink-subtle">Có thể thử thay đổi K hoặc tiếp tục xếp lịch thủ công.</p>
    </Panel>
  </div>;
}

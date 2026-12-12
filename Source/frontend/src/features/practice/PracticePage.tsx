import { Check, Lightbulb, Save, Sparkles } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { FormField, SelectInput } from '../../components/ui/FormField';
import Panel from '../../components/ui/Panel';
import ResultPanel from './ResultPanel';
import SlotBoard from './SlotBoard';
import UnassignedList from './UnassignedList';
import UnknownView from './UnknownView';
import { MAX_K, usePractice } from './usePractice';

export default function PracticePage() {
  const practice = usePractice();
  const { panel, k } = practice;

  const description = panel.kind === 'unknown' ? 'Xem trạng thái khi bộ kiểm tra dừng trước khi hoàn tất.'
    : panel.kind === 'hint' ? 'Xem môn nên xét tiếp theo và ca có thể gán.'
    : panel.kind === 'result' && panel.tone === 'danger' && panel.title.startsWith('Xung đột') ? 'Hệ thống đánh dấu xung đột ngay khi thả môn vào ca.'
    : panel.kind === 'result' ? `Kiểm tra bộ dữ liệu với giới hạn K = ${k}.`
    : 'Kéo thả môn vào từng ca để thử giải bài toán xếp lịch.';

  const maxOption = Math.max(MAX_K, k, practice.minK);
  const kOptions = Array.from({ length: maxOption - practice.minK + 1 }, (_, i) => practice.minK + i);

  return <>
    <PageHeader title="Tự xếp lịch" description={description} actions={panel.kind === 'unknown' ? undefined : <Button onClick={practice.reset}>Xếp lại</Button>} />
    {practice.loadError && <Alert tone="danger">{practice.loadError}</Alert>}
    {!practice.graph && !practice.loadError && <p role="status" className="text-sm text-ink-muted">Đang tải đồ thị…</p>}
    {practice.graph && panel.kind === 'unknown' && <UnknownView practice={practice} reason={panel.reason} lowerBound={panel.lowerBound} />}
    {practice.graph && panel.kind !== 'unknown' && <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,360px)_minmax(0,1fr)]">
      <UnassignedList practice={practice} />
      <div className="grid gap-5">
        <Panel title="Bảng xếp ca">
          <div className="mb-4 flex flex-wrap items-end gap-2">
            <div className="w-28">
              <FormField label="Giới hạn K">{id => <SelectInput id={id} value={k} onChange={event => practice.changeK(Number(event.target.value))}>
                {kOptions.map(value => <option key={value} value={value}>{value} ca</option>)}
              </SelectInput>}</FormField>
            </div>
            <Button onClick={practice.undo} disabled={!practice.canUndo || practice.busy}>Hoàn tác</Button>
            <Button onClick={practice.hint} disabled={practice.busy}><Lightbulb size={15} aria-hidden="true" />Gợi ý</Button>
            <Button onClick={practice.autoComplete} disabled={practice.busy || practice.unassigned.length === 0}><Sparkles size={15} aria-hidden="true" />Xếp tự động</Button>
            <Button variant="primary" onClick={practice.check} disabled={practice.busy}><Check size={15} aria-hidden="true" />Kiểm tra</Button>
            <Button onClick={practice.saveSchedule} disabled={practice.busy || !practice.canSave}><Save size={15} aria-hidden="true" />Lưu lịch thi</Button>
          </div>
          <SlotBoard practice={practice} />
        </Panel>
        <ResultPanel practice={practice} />
      </div>
    </div>}
  </>;
}

import { FormField, TextInput } from '../../components/ui/FormField';
import Panel from '../../components/ui/Panel';
import type { ExamSettings } from './types';

/** Khối "Cảnh báo": ràng buộc mềm, chỉ nhắc chứ không chặn việc xếp lịch. */
export default function WarningsPanel({ settings, onChange }: { settings: ExamSettings; onChange: (next: ExamSettings) => void }) {
  const invalid = !Number.isInteger(settings.max_exams_per_day) || settings.max_exams_per_day < 1;
  return <Panel title="Cảnh báo">
    <FormField label="Cảnh báo khi sinh viên thi từ (môn/ngày)">{id => <TextInput id={id} type="number" min={1}
      value={Number.isNaN(settings.max_exams_per_day) ? '' : settings.max_exams_per_day} aria-invalid={invalid || undefined}
      onChange={event => onChange({ ...settings, max_exams_per_day: event.target.valueAsNumber })} />}</FormField>
    <p className="mt-3 text-[13px] text-ink-subtle">Sinh viên đạt ngưỡng này được đánh dấu ở trang Lịch thi.</p>
  </Panel>;
}

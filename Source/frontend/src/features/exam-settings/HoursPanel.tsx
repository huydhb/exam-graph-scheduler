import Alert from '../../components/ui/Alert';
import DataTable, { type Column } from '../../components/ui/DataTable';
import { FormField, SelectInput, TextInput } from '../../components/ui/FormField';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import { CellInput } from './CellInput';
import { defaultSlot } from './calendar';
import type { ExamSettings, SlotTime } from './types';
import type { SettingsValidation, SlotStatus } from './validation';

const MAX_SLOTS_PER_DAY = 6;

interface SlotRow { index: number; slot: SlotTime; status: SlotStatus }

/** Khối "Giờ thi": số ca, K, giờ từng ca và ngày bắt đầu kỳ thi. */
export default function HoursPanel({ settings, validation, onChange }: {
  settings: ExamSettings; validation: SettingsValidation; onChange: (next: ExamSettings) => void;
}) {
  function setSlotsPerDay(count: number) {
    const slots = settings.slot_times.slice(0, count);
    while (slots.length < count) slots.push(defaultSlot(slots[slots.length - 1]));
    onChange({ ...settings, slots_per_day: count, slot_times: slots });
  }

  function setSlotTime(index: number, field: keyof SlotTime, value: string) {
    onChange({ ...settings, slot_times: settings.slot_times.map((slot, i) => (i === index ? { ...slot, [field]: value } : slot)) });
  }

  const rows: SlotRow[] = settings.slot_times.map((slot, index) => ({ index, slot, status: validation.slotStatuses[index] }));
  const columns: Column<SlotRow>[] = [
    { key: 'slot', header: 'Ca trong ngày', cell: row => `Ca ${row.index + 1}` },
    { key: 'start', header: 'Bắt đầu', cell: row => <CellInput type="time" aria-label={`Giờ bắt đầu Ca ${row.index + 1}`} value={row.slot.start}
      invalid={row.status.tone === 'danger'} onChange={event => setSlotTime(row.index, 'start', event.target.value)} /> },
    { key: 'end', header: 'Kết thúc', cell: row => <CellInput type="time" aria-label={`Giờ kết thúc Ca ${row.index + 1}`} value={row.slot.end}
      invalid={row.status.tone === 'danger'} onChange={event => setSlotTime(row.index, 'end', event.target.value)} /> },
    { key: 'status', header: 'Trạng thái', cell: row => <StatusBadge tone={row.status.tone}>{row.status.label}</StatusBadge> },
  ];

  const kInvalid = !Number.isInteger(settings.max_slots) || settings.max_slots < 1;
  return <Panel title="Giờ thi">
    <div className="grid gap-4 sm:grid-cols-2">
      <FormField label="Số ca mỗi ngày">{id => <SelectInput id={id} value={settings.slots_per_day} onChange={event => setSlotsPerDay(Number(event.target.value))}>
        {Array.from({ length: MAX_SLOTS_PER_DAY }, (_, i) => i + 1).map(count => <option key={count} value={count}>{count}</option>)}
      </SelectInput>}</FormField>
      <div>
        <FormField label="Số ca tối đa K">{id => <TextInput id={id} type="number" min={1} value={Number.isNaN(settings.max_slots) ? '' : settings.max_slots}
          aria-invalid={kInvalid || undefined} onChange={event => onChange({ ...settings, max_slots: event.target.valueAsNumber })} />}</FormField>
      </div>
    </div>
    <div className="mt-4"><DataTable caption="Giờ bắt đầu và kết thúc từng ca trong ngày" columns={columns} rows={rows} getRowKey={row => String(row.index)} /></div>
    {validation.slotErrors.length > 0 && <div className="mt-3"><Alert tone="danger">{validation.slotErrors.map(message => <p key={message}>{message}</p>)}</Alert></div>}
    <div className="mt-4">
      <FormField label="Ngày bắt đầu kỳ thi">{id => <TextInput id={id} type="date" value={settings.start_date} onChange={event => onChange({ ...settings, start_date: event.target.value })} />}</FormField>
    </div>
    {validation.generalErrors.length > 0 && <div className="mt-4"><Alert tone="danger">{validation.generalErrors.map(message => <p key={message}>{message}</p>)}</Alert></div>}
  </Panel>;
}

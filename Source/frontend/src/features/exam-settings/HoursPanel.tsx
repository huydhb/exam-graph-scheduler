import Alert from '../../components/ui/Alert';
import DataTable, { type Column } from '../../components/ui/DataTable';
import { FormField, SelectInput, TextInput } from '../../components/ui/FormField';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import { CellInput } from './CellInput';
import { defaultSlot, weekdays } from './calendar';
import type { ExamSettings, SlotTime } from './types';
import type { SettingsValidation, SlotStatus } from './validation';

const MAX_SLOTS_PER_DAY = 6;

interface SlotRow { index: number; slot: SlotTime; status: SlotStatus }

/** Khối "Giờ thi": số ca, K, giờ từng ca, ngày bắt đầu, ngày nghỉ và ngưỡng cảnh báo thi dồn. */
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

  function toggleDayOff(id: (typeof weekdays)[number]['id']) {
    const daysOff = settings.days_off.includes(id) ? settings.days_off.filter(day => day !== id) : [...settings.days_off, id];
    onChange({ ...settings, days_off: daysOff });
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
    <div className="mt-4 grid gap-4 sm:grid-cols-2">
      <FormField label="Ngày bắt đầu kỳ thi">{id => <TextInput id={id} type="date" value={settings.start_date} onChange={event => onChange({ ...settings, start_date: event.target.value })} />}</FormField>
      <FormField label="Cảnh báo khi sinh viên thi quá (môn/ngày)">{id => <TextInput id={id} type="number" min={1} value={Number.isNaN(settings.max_exams_per_day) ? '' : settings.max_exams_per_day}
        onChange={event => onChange({ ...settings, max_exams_per_day: event.target.valueAsNumber })} />}</FormField>
    </div>
    <fieldset className="mt-4">
      <legend className="mb-1.5 text-[13px] font-semibold text-ink">Ngày nghỉ</legend>
      <div className="flex flex-wrap gap-2">
        {weekdays.map(day => {
          const off = settings.days_off.includes(day.id);
          return <label key={day.id} title={day.long}
            className={`flex h-9 min-w-11 cursor-pointer items-center justify-center rounded-control border px-3 text-[13px] font-medium transition-colors focus-within:outline-3 focus-within:outline-primary ${off ? 'border-primary bg-primary-soft text-primary-strong' : 'border-line bg-white text-ink-muted hover:bg-canvas'}`}>
            <input type="checkbox" className="sr-only" checked={off} onChange={() => toggleDayOff(day.id)} />{day.short}
          </label>;
        })}
      </div>
    </fieldset>
    {validation.generalErrors.length > 0 && <div className="mt-4"><Alert tone="danger">{validation.generalErrors.map(message => <p key={message}>{message}</p>)}</Alert></div>}
  </Panel>;
}

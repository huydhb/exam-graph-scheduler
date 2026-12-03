import { useState } from 'react';
import { slotColor } from '../../components/ui/slotColors';
import { formatDate, weekdayName } from '../exam-settings/calendar';
import type { ExamSettings } from '../exam-settings/types';
import { toCards, type GridWeek } from './grid';
import SubjectCard from './SubjectCard';
import type { ScheduleAllocation } from './types';

export interface MoveAttempt { subject_id: string; to_color: number }

/**
 * Lưới Ngày × Ca của một tuần. Kéo thẻ môn sang ô khác để đổi ca; hoặc bấm thẻ rồi bấm ô đích.
 * Màu thẻ theo ca trong ngày (Ca 1, Ca 2, …) để đọc lưới nhanh.
 */
export default function ScheduleGrid({ week, settings, allocationsByColor, subjectNames, selectedId, attempt, disabled, onSelect, onMove }: {
  week: GridWeek; settings: ExamSettings; allocationsByColor: Map<number, ScheduleAllocation[]>; subjectNames: Map<string, string>;
  selectedId: string | null; attempt: MoveAttempt | null; disabled: boolean;
  onSelect: (subjectId: string | null) => void; onMove: (subjectId: string, toColor: number) => void;
}) {
  const [dragOver, setDragOver] = useState<number | null>(null);
  const perDay = settings.slots_per_day;
  const nameOf = (id: string) => subjectNames.get(id) ?? id;

  function drop(colorId: number, subjectId: string | null) {
    setDragOver(null);
    if (subjectId && !disabled) { onSelect(null); onMove(subjectId, colorId); }
  }

  return <div className="overflow-x-auto rounded-lg border border-line">
    <table className="w-full min-w-[760px] table-fixed border-collapse text-left">
      <caption className="sr-only">Lưới lịch thi theo ngày và ca</caption>
      <thead className="bg-canvas">
        <tr>
          <th scope="col" className="w-[116px] px-3 py-2.5 text-xs font-semibold text-ink-muted">Ca thi / Ngày</th>
          {week.days.map(day => <th key={day.date} scope="col" className="px-3 py-2.5 text-xs font-semibold text-ink-muted">
            {weekdayName(day.date)}<span className="block font-normal text-ink-subtle">{formatDate(day.date)}</span>
          </th>)}
        </tr>
      </thead>
      <tbody>
        {Array.from({ length: perDay }, (_, slot) => <tr key={slot} className="border-t border-line align-top">
          <th scope="row" className="bg-canvas/60 px-3 py-3 text-left text-xs font-semibold text-ink">
            Ca {slot + 1}<span className="block font-normal text-ink-subtle">{settings.slot_times[slot]?.start}–{settings.slot_times[slot]?.end}</span>
          </th>
          {week.days.map(day => {
            const colorId = day.dayIndex * perDay + slot;
            const cards = toCards(allocationsByColor.get(colorId) ?? []);
            const isAttemptTarget = attempt?.to_color === colorId;
            const label = `Chuyển ${selectedId ?? 'môn'} vào Ca ${slot + 1} · ${formatDate(day.date)}`;
            return <td key={day.date} onDragOver={event => { event.preventDefault(); setDragOver(colorId); }} onDragLeave={() => setDragOver(null)}
              onDrop={event => { event.preventDefault(); drop(colorId, event.dataTransfer.getData('text/plain')); }}
              onClick={selectedId ? () => drop(colorId, selectedId) : undefined}
              onKeyDown={selectedId ? event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); drop(colorId, selectedId); } } : undefined}
              tabIndex={selectedId ? 0 : undefined} aria-label={selectedId ? label : undefined}
              className={`border-l border-line p-1.5 transition-colors ${dragOver === colorId ? 'bg-primary-soft' : ''} ${selectedId ? 'cursor-pointer hover:bg-primary-soft/60' : ''}`}>
              <div className="grid gap-1.5">
                {cards.length === 0 && !isAttemptTarget && <span className="py-3 text-center text-ink-subtle" aria-label="Ô trống">—</span>}
                {cards.map(card => <SubjectCard key={card.subject_id} card={card} name={nameOf(card.subject_id)} color={slotColor(slot)}
                  selected={selectedId === card.subject_id} danger={attempt?.subject_id === card.subject_id}
                  onSelect={() => onSelect(selectedId === card.subject_id ? null : card.subject_id)}
                  onDragStart={event => { event.dataTransfer.setData('text/plain', card.subject_id); event.dataTransfer.effectAllowed = 'move'; }} />)}
                {isAttemptTarget && attempt && (() => {
                  const source = [...allocationsByColor.values()].flat().filter(item => item.subject_id === attempt.subject_id);
                  const [ghost] = toCards(source);
                  return ghost ? <SubjectCard card={ghost} name={nameOf(ghost.subject_id)} color={slotColor(slot)} danger ghost /> : null;
                })()}
              </div>
            </td>;
          })}
        </tr>)}
      </tbody>
    </table>
  </div>;
}

import { useState } from 'react';
import { slotColor } from '../../components/ui/slotColors';
import PracticeCard from './PracticeCard';
import SubjectMenu from './SubjectMenu';
import type { Practice } from './usePractice';

/** K cột "Ca 1 … Ca K"; thả môn vào cột để xếp ca, kéo thẻ sang cột khác để đổi ca. */
export default function SlotBoard({ practice }: { practice: Practice }) {
  const { k, assignment, byId, conflictIds, panel } = practice;
  const [over, setOver] = useState<number | null>(null);
  const ghost = panel.kind === 'hint' ? panel.hint.actions[panel.hint.actions.length - 1] : null;

  return <div className="grid gap-3 [grid-template-columns:repeat(auto-fit,minmax(170px,1fr))]">
    {Array.from({ length: k }, (_, color) => {
      const members = Object.entries(assignment).filter(([, value]) => value === color).map(([id]) => id);
      const accent = slotColor(color);
      return <section key={color} aria-label={`Ca ${color + 1}`}
        onDragOver={event => { event.preventDefault(); setOver(color); }} onDragLeave={() => setOver(null)}
        onDrop={event => { event.preventDefault(); setOver(null); const id = event.dataTransfer.getData('text/plain'); if (id) practice.place(id, color); }}
        className={`min-h-36 rounded-lg border border-line p-3 transition-colors ${over === color ? 'bg-primary-soft' : 'bg-white'}`}>
        <div className="mb-3 flex items-center justify-between">
          <h3 className="text-[17px] font-semibold tracking-tight text-ink">Ca {color + 1}</h3>
          <span className="rounded-md px-2 py-0.5 text-[11px] font-semibold" style={{ color: accent, backgroundColor: `color-mix(in srgb, ${accent} 12%, white)` }}>{members.length} môn</span>
        </div>
        <div className="grid gap-2">
          {members.map(id => {
            const isLocked = practice.fixedIds.has(id);
            return <div key={id} className="relative">
              <PracticeCard id={id} name={byId.get(id)?.name ?? id} students={byId.get(id)?.student_count} color={accent} danger={conflictIds.has(id)} locked={isLocked}
                onDragStart={isLocked ? undefined : event => { event.dataTransfer.setData('text/plain', id); event.dataTransfer.effectAllowed = 'move'; }} />
              {!isLocked && <div className="absolute right-1 top-1"><SubjectMenu subjectId={id} currentColor={color} k={k} onPlace={target => practice.place(id, target)} /></div>}
            </div>;
          })}
          {ghost && ghost.to_color === color && <PracticeCard id={ghost.subject_id} name={byId.get(ghost.subject_id)?.name ?? ''} color={accent} suggestion />}
        </div>
      </section>;
    })}
  </div>;
}

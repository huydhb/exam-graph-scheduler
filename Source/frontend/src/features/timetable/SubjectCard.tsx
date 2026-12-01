import type { DragEvent } from 'react';
import type { SubjectCardData } from './grid';

/** Thẻ môn trong ô lịch: kéo thả được, hoặc bấm để chọn rồi bấm ô đích (dành cho bàn phím). */
export default function SubjectCard({ card, name, color, selected = false, danger = false, ghost = false, onSelect, onDragStart }: {
  card: SubjectCardData; name: string; color: string; selected?: boolean; danger?: boolean; ghost?: boolean;
  onSelect?: () => void; onDragStart?: (event: DragEvent<HTMLButtonElement>) => void;
}) {
  const accent = danger ? 'var(--color-danger)' : color;
  const detail = ghost
    ? `Vị trí đang thử · ${card.students} SV`
    : `${card.rooms.length > 0 ? card.rooms.join(' · ') : 'Chưa có phòng'} · ${card.students} SV`;
  return <button type="button" draggable={!ghost} disabled={ghost} onClick={onSelect} onDragStart={onDragStart} aria-pressed={ghost ? undefined : selected}
    className={`block w-full cursor-grab rounded-md border-l-[3px] px-2 py-1.5 text-left transition-shadow active:cursor-grabbing disabled:cursor-default ${selected ? 'ring-2 ring-primary' : ''}`}
    style={{ borderLeftColor: accent, backgroundColor: `color-mix(in srgb, ${accent} 12%, white)` }}>
    <strong className="block text-[11px] font-semibold leading-tight text-ink">{card.subject_id} · {name}</strong>
    <span className={`block text-[10px] leading-tight ${danger ? 'text-danger' : 'text-ink-subtle'}`}>{detail}</span>
  </button>;
}

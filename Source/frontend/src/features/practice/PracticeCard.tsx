import type { DragEvent } from 'react';

/** Thẻ môn trong một ca: kéo thả được, đỏ khi trùng sinh viên, vàng khi là ô gợi ý. */
export default function PracticeCard({ id, name, students, color, danger = false, suggestion = false, locked = false, onDragStart }: {
  id: string; name: string; students?: number; color: string; danger?: boolean; suggestion?: boolean; locked?: boolean;
  onDragStart?: (event: DragEvent<HTMLDivElement>) => void;
}) {
  const accent = suggestion ? 'var(--color-warning)' : danger ? 'var(--color-danger)' : color;
  const canDrag = !locked && Boolean(onDragStart);
  return <div draggable={canDrag} onDragStart={canDrag ? onDragStart : undefined}
    className={`rounded-md border-l-[3px] px-3 py-2 ${canDrag ? 'cursor-grab active:cursor-grabbing' : ''}`}
    style={{ borderLeftColor: accent, backgroundColor: `color-mix(in srgb, ${accent} 12%, white)` }}>
    <strong className="block text-xs font-semibold text-ink">{suggestion ? `Gợi ý · ${id}` : `${id} · ${name}`}</strong>
    <span className={`block text-[11px] ${suggestion ? 'text-warning' : danger ? 'text-danger' : 'text-ink-subtle'}`}>
      {suggestion ? name : `${students ?? 0} sinh viên${locked ? ' · Khóa cố định' : ''}`}
    </span>
  </div>;
}

import { EllipsisVertical } from 'lucide-react';
import { useState } from 'react';

/** Nút ⋮ của từng môn: chuyển vào một ca bằng bàn phím hoặc chuột, thay cho kéo thả. */
export default function SubjectMenu({ subjectId, currentColor, k, onPlace }: {
  subjectId: string; currentColor: number | undefined; k: number; onPlace: (color: number | null) => void;
}) {
  const [open, setOpen] = useState(false);
  const choose = (color: number | null) => { setOpen(false); onPlace(color); };
  return <div className="relative" onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false); }}
    onKeyDown={event => { if (event.key === 'Escape') setOpen(false); }}>
    <button type="button" aria-label={`Chuyển ${subjectId} vào ca`} aria-haspopup="menu" aria-expanded={open} onClick={() => setOpen(value => !value)}
      className="grid size-7 place-items-center rounded-md text-ink-subtle transition-colors hover:bg-canvas hover:text-ink">
      <EllipsisVertical size={15} aria-hidden="true" />
    </button>
    {open && <div role="menu" className="absolute right-0 z-20 mt-1 grid min-w-36 gap-0.5 rounded-lg border border-line bg-white p-1 shadow-lg">
      {Array.from({ length: k }, (_, color) => <button key={color} type="button" role="menuitem" disabled={currentColor === color} onClick={() => choose(color)}
        className="rounded-md px-3 py-1.5 text-left text-[13px] text-ink hover:bg-canvas disabled:text-ink-subtle">Chuyển vào Ca {color + 1}</button>)}
      {currentColor !== undefined && <button type="button" role="menuitem" onClick={() => choose(null)}
        className="rounded-md px-3 py-1.5 text-left text-[13px] text-danger hover:bg-danger-soft">Bỏ xếp</button>}
    </div>}
  </div>;
}

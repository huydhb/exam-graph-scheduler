import { useLocation } from 'react-router-dom';
import { useActiveDataset } from './ActiveDatasetContext';
import { findNavItem } from './navigation';

export default function Topbar() {
  const { pathname } = useLocation();
  const { dataset } = useActiveDataset();
  const current = findNavItem(pathname);
  return <header className="flex min-h-14 items-center justify-between gap-3 border-b border-line bg-white px-4 lg:px-9">
    <nav aria-label="Vị trí hiện tại" className="truncate text-[13px] text-ink-subtle">
      ExamGraph <span aria-hidden="true">/</span>{' '}
      <span className="font-semibold text-ink">{current?.label ?? 'Không tìm thấy trang'}</span>
    </nav>
    <div className="flex shrink-0 items-center gap-3 text-[13px]">
      <span className="rounded-md bg-primary-soft px-2 py-1 text-[11px] font-semibold text-primary-strong">Dữ liệu</span>
      <span className="flex items-center gap-1.5 text-ink-muted">
        <span className="size-2 rounded-full bg-success" aria-hidden="true" />
        {dataset.name} · {dataset.subjects} môn
      </span>
    </div>
  </header>;
}

import { useEffect } from 'react';
import type { ExportInfo } from './types';

const VISIBLE_MS = 6000;

/** Thông báo nổi góc phải dưới sau khi xuất Excel; tự tắt sau vài giây. */
export default function ExportToast({ info, onDismiss }: { info: ExportInfo | null; onDismiss: () => void }) {
  useEffect(() => {
    if (!info) return;
    const timer = window.setTimeout(onDismiss, VISIBLE_MS);
    return () => window.clearTimeout(timer);
  }, [info, onDismiss]);

  if (!info) return null;
  return <div role="status" className="fixed bottom-5 right-5 z-40 max-w-sm rounded-lg bg-success-soft px-4 py-3 text-[13px] text-success shadow-lg">
    <strong className="block text-sm">Đã xuất thời khóa biểu</strong>
    File {info.file_name} gồm {info.subjects} môn, giờ thi, phòng và danh sách phân phòng.
  </div>;
}

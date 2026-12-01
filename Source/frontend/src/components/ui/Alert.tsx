import type { ReactNode } from 'react';
import { toneClasses, type Tone } from './StatusBadge';

/** Thông báo trong trang: thông tin (xanh), thành công (lục), cảnh báo (vàng), lỗi (đỏ). */
export default function Alert({ tone = 'info', children }: { tone?: Exclude<Tone, 'neutral'>; children: ReactNode }) {
  return <div role={tone === 'danger' ? 'alert' : 'status'} className={`rounded-lg px-4 py-3 text-[13px] ${toneClasses[tone]}`}>{children}</div>;
}

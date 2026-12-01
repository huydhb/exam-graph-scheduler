import type { ReactNode } from 'react';
import { toneClasses, type Tone } from './StatusBadge';

/** Thông báo trong trang: thông tin (xanh), cảnh báo (vàng), lỗi (đỏ). */
export default function Alert({ tone = 'info', children }: { tone?: Exclude<Tone, 'success' | 'neutral'>; children: ReactNode }) {
  return <p role={tone === 'danger' ? 'alert' : 'status'} className={`rounded-lg px-4 py-3 text-[13px] ${toneClasses[tone]}`}>{children}</p>;
}

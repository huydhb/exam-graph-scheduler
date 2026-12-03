import type { ReactNode } from 'react';

export type Tone = 'success' | 'info' | 'warning' | 'danger' | 'neutral';

export const toneClasses: Record<Tone, string> = {
  success: 'bg-success-soft text-success',
  info: 'bg-primary-soft text-primary-strong',
  warning: 'bg-warning-soft text-warning',
  danger: 'bg-danger-soft text-danger',
  neutral: 'bg-canvas text-ink-muted',
};

/** Nhãn trạng thái nhỏ: Hợp lệ, Đã chuẩn hóa mã, Bỏ dòng trùng, Thiếu MSSV… */
export default function StatusBadge({ tone = 'neutral', children }: { tone?: Tone; children: ReactNode }) {
  return <span className={`inline-flex items-center whitespace-nowrap rounded-md px-2 py-0.5 text-[11px] font-semibold ${toneClasses[tone]}`}>{children}</span>;
}

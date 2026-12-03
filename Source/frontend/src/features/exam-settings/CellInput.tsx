import type { InputHTMLAttributes, SelectHTMLAttributes } from 'react';

const cell = 'h-8 w-full rounded-md border border-transparent bg-transparent px-2 text-[13px] text-ink transition-colors hover:border-line focus:border-primary focus:bg-white';

/** Ô nhập gọn đặt ngay trong bảng; chỉ hiện viền khi rê chuột hoặc đang sửa. */
export function CellInput({ invalid = false, className = '', ...props }: InputHTMLAttributes<HTMLInputElement> & { invalid?: boolean }) {
  return <input aria-invalid={invalid || undefined} className={`${cell} ${invalid ? 'border-danger/50 bg-danger-soft/40' : ''} ${className}`} {...props} />;
}

export function CellSelect({ invalid = false, className = '', ...props }: SelectHTMLAttributes<HTMLSelectElement> & { invalid?: boolean }) {
  return <select aria-invalid={invalid || undefined} className={`${cell} ${invalid ? 'border-danger/50 bg-danger-soft/40' : ''} ${className}`} {...props} />;
}

import type { ReactNode } from 'react';

/** Khối nội dung trắng bo góc; tiêu đề và nút góc phải là tùy chọn. */
export default function Panel({ title, actions, children, className = '' }: {
  title?: string; actions?: ReactNode; children: ReactNode; className?: string;
}) {
  return <section className={`rounded-panel border border-line bg-white p-5 ${className}`}>
    {(title || actions) && <div className="mb-4 flex items-center justify-between gap-3">
      {title && <h2 className="text-[19px] font-semibold tracking-tight text-ink">{title}</h2>}
      {actions}
    </div>}
    {children}
  </section>;
}

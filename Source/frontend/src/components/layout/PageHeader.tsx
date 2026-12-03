import type { ReactNode } from 'react';

/** Tiêu đề + mô tả trang, nút hành động chính (nếu có) nằm bên phải. */
export default function PageHeader({ title, description, actions }: {
  title: string; description?: string; actions?: ReactNode;
}) {
  return <header className="mb-6 flex flex-wrap items-start justify-between gap-4">
    <div className="min-w-0">
      <h1 className="text-[28px] font-bold leading-tight tracking-tight text-ink lg:text-[32px]">{title}</h1>
      {description && <p className="mt-1.5 text-[15px] text-ink-muted">{description}</p>}
    </div>
    {actions && <div className="flex shrink-0 items-center gap-2">{actions}</div>}
  </header>;
}

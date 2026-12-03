import type { ReactNode } from 'react';

/** Danh sách "nhãn … giá trị" căn hai đầu, ví dụ thông tin bộ dữ liệu đang dùng. */
export default function KeyValueList({ items }: { items: { label: string; value: ReactNode }[] }) {
  return <dl>
    {items.map(item => <div key={item.label} className="flex items-center justify-between border-b border-line py-3 text-[13px] last:border-b-0">
      <dt className="text-ink-muted">{item.label}</dt>
      <dd className="m-0 font-semibold text-ink">{item.value}</dd>
    </div>)}
  </dl>;
}

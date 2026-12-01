import { useId, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes } from 'react';

const control = 'h-10 w-full rounded-control border border-line bg-white px-3 text-sm text-ink transition-colors focus:border-primary disabled:bg-canvas disabled:text-ink-subtle';

/** Nhãn + ô nhập; render-prop đưa `id` vào đúng ô để nhãn bấm được. */
export function FormField({ label, children }: { label: string; children: (id: string) => ReactNode }) {
  const id = useId();
  return <div className="flex flex-col gap-1.5">
    <label htmlFor={id} className="text-[13px] font-semibold text-ink">{label}</label>
    {children(id)}
  </div>;
}

export function TextInput({ className = '', ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return <input className={`${control} ${className}`} {...props} />;
}

export function SelectInput({ className = '', ...props }: SelectHTMLAttributes<HTMLSelectElement>) {
  return <select className={`${control} ${className}`} {...props} />;
}

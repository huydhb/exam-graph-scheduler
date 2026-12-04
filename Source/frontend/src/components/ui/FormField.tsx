import { ChevronDown } from 'lucide-react';
import { useId, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes } from 'react';

const controlBase = 'w-full rounded-control border border-line bg-white text-ink transition-colors focus:border-primary disabled:bg-canvas disabled:text-ink-subtle';

/** Nhãn + ô nhập; render-prop đưa `id` vào đúng ô để nhãn bấm được. */
export function FormField({ label, children }: { label: string; children: (id: string) => ReactNode }) {
  const id = useId();
  return <div className="flex flex-col gap-1.5">
    <label htmlFor={id} className="text-[13px] font-semibold text-ink">{label}</label>
    {children(id)}
  </div>;
}

export function TextInput({ compact = false, className = '', ...props }: InputHTMLAttributes<HTMLInputElement> & { compact?: boolean }) {
  const sizeClass = compact ? 'h-8 px-2.5 text-[13px]' : 'h-10 px-3 text-sm';
  return <input className={`${controlBase} ${sizeClass} ${className}`} {...props} />;
}

export function SelectInput({ compact = false, className = '', ...props }: SelectHTMLAttributes<HTMLSelectElement> & { compact?: boolean }) {
  const sizeClass = compact
    ? 'h-8 pl-2.5 pr-7 py-0 text-[13px] leading-[30px]'
    : 'h-10 pl-3 pr-9 py-0 text-sm leading-[38px]';
  return (
    <div className="relative w-full">
      <select className={`${controlBase} select-control cursor-pointer disabled:cursor-not-allowed ${sizeClass} ${className}`} {...props} />
      <ChevronDown
        size={compact ? 14 : 16}
        aria-hidden="true"
        className={`pointer-events-none absolute top-1/2 -translate-y-1/2 text-ink-muted ${compact ? 'right-2' : 'right-2.5'}`}
      />
    </div>
  );
}

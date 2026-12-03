import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { Link, type LinkProps } from 'react-router-dom';

type Variant = 'primary' | 'secondary';

const base = 'inline-flex min-h-10 items-center justify-center gap-2 rounded-control border px-4 text-sm font-semibold transition-colors disabled:cursor-not-allowed';
const variants: Record<Variant, string> = {
  primary: 'border-primary bg-primary text-white hover:bg-primary-strong disabled:border-line disabled:bg-canvas disabled:text-ink-subtle',
  secondary: 'border-line bg-white text-ink hover:bg-canvas disabled:text-ink-subtle',
};
const small = 'min-h-8 px-3 text-[13px]';

interface Shared { variant?: Variant; compact?: boolean; children: ReactNode }

export function Button({ variant = 'secondary', compact = false, className = '', type = 'button', ...props }:
  Shared & Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'>) {
  return <button type={type} className={`${base} ${variants[variant]} ${compact ? small : ''} ${className}`} {...props} />;
}

export function ButtonLink({ variant = 'secondary', compact = false, className = '', ...props }:
  Shared & Omit<LinkProps, 'children'>) {
  return <Link className={`${base} ${variants[variant]} ${compact ? small : ''} ${className}`} {...props} />;
}

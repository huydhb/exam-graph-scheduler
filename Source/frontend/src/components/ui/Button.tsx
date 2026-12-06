import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { Link, type LinkProps } from 'react-router-dom';

type Variant = 'primary' | 'secondary';

const base = 'inline-flex items-center justify-center gap-2 rounded-control border font-semibold transition-colors disabled:cursor-not-allowed';
const variants: Record<Variant, string> = {
  primary: 'border-primary bg-primary text-white hover:bg-primary-strong disabled:border-line disabled:bg-canvas disabled:text-ink-subtle',
  secondary: 'border-line bg-white text-ink hover:bg-canvas disabled:text-ink-subtle',
};
const regular = 'min-h-10 px-4 text-sm';
const small = 'min-h-8 px-3 text-[13px]';
const iconRegular = 'size-10 p-0 text-sm';
const iconSmall = 'size-8 p-0 text-[13px]';

interface Shared { variant?: Variant; compact?: boolean; iconOnly?: boolean; children: ReactNode }

function buttonSizeClass(compact: boolean, iconOnly: boolean): string {
  if (iconOnly) return compact ? iconSmall : iconRegular;
  return compact ? small : regular;
}

export function Button({ variant = 'secondary', compact = false, iconOnly = false, className = '', type = 'button', ...props }:
  Shared & Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'>) {
  return <button type={type} className={`${base} ${variants[variant]} ${buttonSizeClass(compact, iconOnly)} ${className}`} {...props} />;
}

export function ButtonLink({ variant = 'secondary', compact = false, iconOnly = false, className = '', ...props }:
  Shared & Omit<LinkProps, 'children'>) {
  return <Link className={`${base} ${variants[variant]} ${buttonSizeClass(compact, iconOnly)} ${className}`} {...props} />;
}

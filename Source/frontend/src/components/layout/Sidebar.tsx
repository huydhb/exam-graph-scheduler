import { Network } from 'lucide-react';
import { Link, NavLink } from 'react-router-dom';
import { helpNavigation, mainNavigation, type NavItem } from './navigation';

function NavItemLink({ item, className = '' }: { item: NavItem; className?: string }) {
  return <NavLink to={item.path} end={item.path === '/'}
    className={({ isActive }) => [
      'relative flex shrink-0 items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors',
      isActive
        ? 'bg-primary-soft font-semibold text-primary-strong before:absolute before:inset-y-1.5 before:left-0 before:w-[3px] before:rounded-full before:bg-primary'
        : 'font-medium text-ink-muted hover:bg-canvas hover:text-ink',
      className,
    ].join(' ')}>
    <item.icon size={18} aria-hidden="true" />{item.label}
  </NavLink>;
}

export default function Sidebar() {
  return <aside className="border-b border-line bg-white lg:sticky lg:top-0 lg:flex lg:h-screen lg:flex-col lg:border-b-0 lg:border-r">
    <Link to="/" className="flex items-center gap-2.5 px-5 py-4 text-[22px] font-bold tracking-tight text-ink lg:py-6">
      <Network className="text-primary" size={26} aria-hidden="true" />ExamGraph
    </Link>
    <nav aria-label="Điều hướng chính" className="flex gap-1 overflow-x-auto px-3 pb-3 [scrollbar-width:none] lg:flex-1 lg:flex-col lg:overflow-visible lg:pb-0">
      {mainNavigation.map(item => <NavItemLink key={item.path} item={item} />)}
      <NavItemLink item={helpNavigation} className="lg:hidden" />
    </nav>
    <div className="hidden px-3 pb-5 lg:block">
      <NavItemLink item={helpNavigation} />
      <p className="mt-4 px-3 text-xs text-ink-subtle">Đồ án Lý thuyết đồ thị</p>
    </div>
  </aside>;
}

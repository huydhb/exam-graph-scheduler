import {
  BookOpen, CalendarDays, ChartNoAxesColumn, Database, House, LayoutGrid, Network, Settings2,
  type LucideIcon,
} from 'lucide-react';

export interface NavItem { path: string; label: string; icon: LucideIcon }

/** 7 trang làm việc chính, theo đúng thứ tự trên thanh điều hướng của Figma. */
export const mainNavigation: NavItem[] = [
  { path: '/', label: 'Tổng quan', icon: House },
  { path: '/datasets', label: 'Dữ liệu', icon: Database },
  { path: '/settings', label: 'Thiết lập', icon: Settings2 },
  { path: '/graph', label: 'Đồ thị & Mô phỏng', icon: Network },
  { path: '/practice', label: 'Tự xếp lịch', icon: LayoutGrid },
  { path: '/benchmark', label: 'So sánh', icon: ChartNoAxesColumn },
  { path: '/timetable', label: 'Lịch thi', icon: CalendarDays },
];

/** Trang thứ 8, nằm ở cuối thanh điều hướng. */
export const helpNavigation: NavItem = { path: '/help', label: 'Hướng dẫn', icon: BookOpen };

export function findNavItem(pathname: string): NavItem | undefined {
  return [...mainNavigation, helpNavigation].find(item =>
    item.path === '/' ? pathname === '/' : pathname === item.path || pathname.startsWith(`${item.path}/`));
}

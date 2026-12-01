import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import Topbar from './Topbar';

/** Khung chung của mọi trang: thanh điều hướng bên trái, thanh trên và vùng nội dung. */
export default function AppShell() {
  return <div className="min-h-screen lg:grid lg:grid-cols-[232px_minmax(0,1fr)]">
    <a className="skip-link" href="#main">Đến nội dung chính</a>
    <Sidebar />
    <div className="flex min-w-0 flex-col">
      <Topbar />
      <main id="main" tabIndex={-1} className="mx-auto w-full max-w-[1280px] flex-1 px-4 py-6 lg:px-9 lg:py-8">
        <Outlet />
      </main>
    </div>
  </div>;
}

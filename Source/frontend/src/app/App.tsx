import { lazy, Suspense, useState } from 'react';
import { NavLink, Route, Routes, Link } from 'react-router-dom';
import { CalendarDays, ChartNoAxesColumn, Database, LayoutDashboard, Network, Settings2 } from 'lucide-react';
import DashboardPage from '../features/dashboard/DashboardPage';
import DatasetsPage from '../features/datasets/DatasetsPage';
import FeaturePlaceholder from '../components/ui/FeaturePlaceholder';
import { checkHealth } from '../services/api';

const GraphPage = lazy(() => import('../features/graph/GraphPage'));
const navigation = [
  { path: '/', label: 'Tổng quan', icon: LayoutDashboard },
  { path: '/datasets', label: 'Dữ liệu', icon: Database },
  { path: '/settings', label: 'Thiết lập', icon: Settings2 },
  { path: '/graph', label: 'Đồ thị & Mô phỏng', icon: Network },
  { path: '/benchmark', label: 'So sánh', icon: ChartNoAxesColumn },
  { path: '/timetable', label: 'Lịch thi', icon: CalendarDays },
];

export default function App() {
  const [apiStatus, setApiStatus] = useState('Chưa kiểm tra API');
  const [checking, setChecking] = useState(false);
  async function onCheckHealth() {
    setChecking(true);
    try { const health = await checkHealth(); setApiStatus(`${health.service} ${health.version}: kết nối thành công`); }
    catch { setApiStatus('Chưa kết nối được. Hãy khởi động backend tại cổng 8000.'); }
    finally { setChecking(false); }
  }
  return <div className="app-shell"><a className="skip-link" href="#main">Đến nội dung chính</a>
    <aside className="sidebar"><Link to="/" className="brand"><Network aria-hidden="true" /><span>ExamGraph<small>EXAM SCHEDULING</small></span></Link>
      <p className="nav-caption">KHÔNG GIAN LÀM VIỆC</p><nav aria-label="Điều hướng chính">{navigation.map(item =>
        <NavLink key={item.path} to={item.path} end={item.path === '/'}><item.icon size={20} aria-hidden="true" />{item.label}</NavLink>)}</nav>
      <div className="sidebar-footer"><strong>Lý thuyết đồ thị & Ứng dụng</strong><p>HCMUE · Bản khung 0.1</p><Link to="/help">Hướng dẫn bắt đầu</Link></div>
    </aside><div className="workspace"><header className="topbar"><span>Ứng dụng xếp lịch thi tập trung</span><span className="badge">Dữ liệu minh họa</span></header>
      <main id="main" tabIndex={-1}><div className="page-heading"><div><span className="eyebrow">EXAMGRAPH WORKSPACE</span><h1>Xếp lịch thi bằng đồ thị</h1><p>Welsh–Powell & DSATUR · Trực quan, dễ theo dõi.</p></div>
        <button onClick={onCheckHealth} disabled={checking}>{checking ? 'Đang kiểm tra…' : 'Kiểm tra API'}</button></div>
        <p className="api-status" role="status">{apiStatus}</p>
        <Suspense fallback={<p role="status">Đang tải đồ thị…</p>}><Routes>
          <Route path="/" element={<DashboardPage />} /><Route path="/datasets" element={<DatasetsPage />} /><Route path="/graph" element={<GraphPage />} />
          <Route path="/settings" element={<FeaturePlaceholder title="Thiết lập kỳ thi" description="Cấu hình lịch và tài nguyên trước khi xếp thi." tasks={['Ngày và các ca thi không chồng giờ', 'Danh sách phòng và sức chứa', 'Khóa ca cố định, cảnh báo giãn cách']} />} />
          <Route path="/benchmark" element={<FeaturePlaceholder title="So sánh thuật toán" description="Đo trên cùng dataset và cấu hình, tách thời gian thuật toán khỏi animation." tasks={['Số màu / số ca của mỗi thuật toán', 'Thời gian chạy và thông tin lần đo', 'Bảng kết quả và xuất số liệu thực nghiệm']} />} />
          <Route path="/timetable" element={<FeaturePlaceholder title="Thời khóa biểu thi" description="Xem lịch theo ngày/ca; một môn có thể dùng nhiều phòng trong cùng ca." tasks={['Lưới lịch và tra cứu MSSV', 'Kiểm tra trùng sinh viên, phòng và sức chứa', 'Chỉnh sửa có kiểm tra và xuất Excel']} />} />
          <Route path="/help" element={<FeaturePlaceholder title="Hướng dẫn bắt đầu" description="Bản khung hỗ trợ nhóm chia việc và ghép API từng phần." tasks={['Xem dữ liệu minh họa tại Dữ liệu', 'Khám phá đồ thị, kéo đỉnh và chọn cạnh', 'Khởi động FastAPI rồi bấm Kiểm tra API']} />} />
          <Route path="*" element={<section className="panel"><h2>Không tìm thấy trang</h2><Link to="/">Về tổng quan</Link></section>} />
        </Routes></Suspense>
      </main><footer>ExamGraph · Đồ án Lý thuyết đồ thị · Khung phát triển</footer>
    </div></div>;
}

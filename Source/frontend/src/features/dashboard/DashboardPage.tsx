import { ArrowRight, Network } from 'lucide-react';
import { Link } from 'react-router-dom';
import { courses, edges } from '../../mocks/dataset';

export default function DashboardPage() {
  return <>
    <section className="hero panel"><div><span className="eyebrow">TỪ ĐỒ THỊ ĐẾN LỊCH THI</span>
      <h2>Một kỳ thi, mọi thứ rõ ràng.</h2>
      <p>Khám phá xung đột môn học, theo dõi thuật toán và xây dựng lịch thi phù hợp.</p>
      <Link className="button primary" to="/graph">Khám phá đồ thị mẫu <ArrowRight size={18} aria-hidden="true" /></Link>
    </div><Network className="hero-icon" size={120} strokeWidth={1} aria-hidden="true" /></section>
    <div className="stats">{[['Môn học mẫu', courses.length], ['Cạnh xung đột mẫu', edges.length], ['Ca thi', 'Chưa tính'], ['Phân phòng', 'Chưa chạy']].map(([label, value]) =>
      <section className="panel stat" key={label}><p>{label}</p><strong>{value}</strong></section>)}</div>
    <section className="panel"><h2>Quy trình xếp lịch</h2><ol className="workflow">
      {['Nhập và kiểm tra dữ liệu', 'Thiết lập ngày, ca và phòng', 'Tô màu và phân phòng', 'Kiểm tra, tra cứu và xuất lịch'].map((step, index) =>
        <li key={step}><span>{index + 1}</span><div><strong>{step}</strong><p>{index === 0 ? 'Đang có dữ liệu minh họa để dựng giao diện.' : 'Sẽ triển khai trong các bước tiếp theo.'}</p></div></li>)}
    </ol></section>
  </>;
}

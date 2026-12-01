import { useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import { Button } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import { checkHealth } from '../../services/api';

/** Trang Hướng dẫn: nội dung do Vinh viết; tạm thời có nút kiểm tra kết nối API cho nhóm phát triển. */
export default function HelpPage() {
  const [status, setStatus] = useState('Chưa kiểm tra kết nối.');
  const [checking, setChecking] = useState(false);

  async function onCheck() {
    setChecking(true);
    try {
      const health = await checkHealth();
      setStatus(`${health.service} ${health.version}: kết nối thành công.`);
    } catch {
      setStatus('Chưa kết nối được. Hãy khởi động backend tại cổng 8000.');
    } finally {
      setChecking(false);
    }
  }

  return <>
    <PageHeader title="Hướng dẫn" description="Cách dùng ExamGraph từ nhập dữ liệu đến xuất lịch thi." />
    <Panel title="Kiểm tra kết nối máy chủ" actions={<Button onClick={onCheck} disabled={checking}>{checking ? 'Đang kiểm tra…' : 'Kiểm tra API'}</Button>}>
      <p role="status" className="text-sm text-ink-muted">{status}</p>
    </Panel>
  </>;
}

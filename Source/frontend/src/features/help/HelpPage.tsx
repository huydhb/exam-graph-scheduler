import { Minus, Plus } from 'lucide-react';
import { useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import { Button, ButtonLink } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import { checkHealth } from '../../services/api';
import { faqItems, guideSteps } from './content';

/** Kiểm tra kết nối máy chủ, chỉ phục vụ nhóm phát triển nên đặt ở cuối trang. */
function ConnectionCheck() {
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

  return <details className="rounded-panel border border-line bg-white px-5 py-3">
    <summary className="cursor-pointer text-[13px] font-semibold text-ink-muted">Dành cho nhóm phát triển: kiểm tra kết nối máy chủ</summary>
    <div className="mt-3 flex flex-wrap items-center gap-3">
      <Button compact onClick={onCheck} disabled={checking}>{checking ? 'Đang kiểm tra…' : 'Kiểm tra API'}</Button>
      <p role="status" className="text-[13px] text-ink-muted">{status}</p>
    </div>
  </details>;
}

export default function HelpPage() {
  return <>
    <PageHeader title="Hướng dẫn sử dụng" description="Từ dữ liệu đăng ký thi đến thời khóa biểu cá nhân." />
    <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
      <Panel title="Bắt đầu với bộ Nhỏ">
        <ol>
          {guideSteps.map(step => <li key={step.title} className="flex flex-wrap items-center justify-between gap-3 border-b border-line py-3 first:pt-0 last:border-b-0 last:pb-0">
            <div className="min-w-0 flex-1">
              <strong className="block text-sm font-semibold text-ink">{step.title}</strong>
              <span className="text-[13px] text-ink-muted">{step.text}</span>
            </div>
            <ButtonLink to={step.to} compact>{step.action}</ButtonLink>
          </li>)}
        </ol>
      </Panel>

      <Panel title="Câu hỏi thường gặp">
        {faqItems.map(item => <details key={item.question} open={item.openByDefault} className="group border-b border-line py-3 first:pt-0 last:border-b-0 last:pb-0">
          <summary className="flex cursor-pointer list-none items-center justify-between gap-3 text-sm font-semibold text-ink [&::-webkit-details-marker]:hidden">
            {item.question}
            <Plus size={15} className="shrink-0 text-ink-subtle group-open:hidden" aria-hidden="true" />
            <Minus size={15} className="hidden shrink-0 text-ink-subtle group-open:block" aria-hidden="true" />
          </summary>
          <p className="mt-1 text-[13px] text-ink-muted">{item.answer}</p>
        </details>)}
      </Panel>
    </div>
    <div className="mt-5"><ConnectionCheck /></div>
  </>;
}

import { Minus, Plus } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import { ButtonLink } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import { faqItems, guideSteps } from './content';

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
  </>;
}

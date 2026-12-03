import { Download } from 'lucide-react';
import { useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import { Button } from '../../components/ui/Button';
import Tabs from '../../components/ui/Tabs';
import ImportTab from './ImportTab';
import SampleTab from './SampleTab';
import { downloadRegistrationTemplate } from './template';
import { useImportFlow } from './useImportFlow';

const tabs = [{ id: 'import', label: 'Nhập tệp' }, { id: 'samples', label: 'Bộ dữ liệu' }];

const descriptions = {
  empty: 'Nhập đăng ký thi hoặc nạp bộ dữ liệu có sẵn.',
  valid: 'Nhập tệp và kiểm tra trước khi lưu dữ liệu kỳ thi.',
  invalid: 'Rà soát các cột và dòng cần sửa trong tệp tải lên.',
} as const;

export default function DatasetsPage() {
  const [tab, setTab] = useState('import');
  const flow = useImportFlow();
  const description = tab === 'samples' ? 'Chọn bộ dữ liệu có sẵn để tạo bài toán.' : descriptions[flow.stage];

  return <>
    <PageHeader title="Dữ liệu" description={description}
      actions={<Button onClick={downloadRegistrationTemplate}><Download size={16} aria-hidden="true" />Tải tệp mẫu</Button>} />
    <Tabs label="Nguồn dữ liệu" tabs={tabs} value={tab} onChange={setTab} />
    {/* Cả hai tab luôn được dựng, tab không chọn chỉ bị ẩn, để giữ tệp đã chọn khi chuyển tab. */}
    <div id="panel-import" role="tabpanel" aria-labelledby="tab-import" hidden={tab !== 'import'}><ImportTab flow={flow} /></div>
    <div id="panel-samples" role="tabpanel" aria-labelledby="tab-samples" hidden={tab !== 'samples'}><SampleTab /></div>
  </>;
}

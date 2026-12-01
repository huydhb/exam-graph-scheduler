import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import KeyValueList from '../../components/ui/KeyValueList';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';

/** Khối "Bộ dữ liệu đang dùng" hiện khi chưa chọn tệp nào để nhập. */
export default function ActiveDatasetPanel() {
  const { dataset } = useActiveDataset();
  return <Panel title="Bộ dữ liệu đang dùng" actions={<StatusBadge tone="success">Đang dùng</StatusBadge>}>
    <KeyValueList items={[
      { label: 'Tên bộ dữ liệu', value: dataset.name },
      { label: 'Môn thi', value: dataset.subjects },
      { label: 'Sinh viên', value: dataset.students.toLocaleString('vi-VN') },
      { label: 'Phòng thi', value: dataset.rooms },
    ]} />
  </Panel>;
}

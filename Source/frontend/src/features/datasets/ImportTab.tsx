import Alert from '../../components/ui/Alert';
import FileDropzone from '../../components/ui/FileDropzone';
import Panel from '../../components/ui/Panel';
import ActiveDatasetPanel from './ActiveDatasetPanel';
import ImportPreview from './ImportPreview';
import { fileOf } from './rows';
import type { ImportFlow } from './useImportFlow';

const ACCEPT = '.xlsx,.csv';

/** Tab "Nhập tệp": hai vùng tải tệp, rồi bảng xem trước hoặc thông tin bộ đang dùng. */
export default function ImportTab({ flow }: { flow: ImportFlow }) {
  const { registration, rooms, result, busy, error, confirmed } = flow;
  const fileError = (file: 'registration' | 'rooms') => result?.errors.find(item => fileOf(item) === file && item.row == null)?.message;
  const registrationError = fileError('registration');
  const roomsError = fileError('rooms');

  return <div className="grid gap-5">
    <div className="grid gap-5 lg:grid-cols-2">
      <Panel title="Danh sách đăng ký thi">
        <FileDropzone label="Chọn tệp danh sách đăng ký thi" accept={ACCEPT} fileName={registration?.name}
          hint={registrationError ?? 'Có các cột MSSV, Mã môn, Tên môn'} invalid={Boolean(registrationError)} onFileSelected={flow.chooseRegistration} />
      </Panel>
      <Panel title="Danh sách phòng thi">
        <FileDropzone label="Chọn tệp danh sách phòng thi" accept={ACCEPT} fileName={rooms?.name}
          hint={roomsError ?? 'Có các cột Mã phòng, Sức chứa'} invalid={Boolean(roomsError)} onFileSelected={flow.chooseRooms} />
      </Panel>
    </div>
    {error && <Alert tone="danger">{error}</Alert>}
    {busy && !result && <p role="status" className="text-sm text-ink-muted">Đang kiểm tra tệp…</p>}
    {result ? <ImportPreview result={result} busy={busy} confirmed={confirmed} onConfirm={flow.confirm} /> : <ActiveDatasetPanel />}
  </div>;
}

import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import DataTable, { type Column } from '../../components/ui/DataTable';
import Panel from '../../components/ui/Panel';
import StatusBadge, { type Tone } from '../../components/ui/StatusBadge';
import type { ImportResult, PreviewRow, RowResult } from './types';

const resultBadge: Record<RowResult, { tone: Tone; label: string }> = {
  valid: { tone: 'success', label: 'Hợp lệ' },
  normalized: { tone: 'info', label: 'Đã chuẩn hóa mã' },
  duplicate: { tone: 'warning', label: 'Bỏ dòng trùng' },
  missing_mssv: { tone: 'danger', label: 'Thiếu MSSV' },
  formula_blocked: { tone: 'danger', label: 'Chặn ô công thức' },
};

const columns: Column<PreviewRow>[] = [
  { key: 'row', header: 'Dòng', cell: row => row.row, className: 'w-20' },
  { key: 'mssv', header: 'MSSV', cell: row => row.mssv },
  { key: 'ma_mon', header: 'Mã môn', cell: row => row.ma_mon },
  { key: 'ten_mon', header: 'Tên môn', cell: row => row.ten_mon },
  { key: 'result', header: 'Kết quả', cell: row => <StatusBadge tone={resultBadge[row.result].tone}>{resultBadge[row.result].label}</StatusBadge> },
];

const MAX_LISTED_ERRORS = 3;

function errorMessage(result: ImportResult): string {
  const blockedRows = result.errors.filter(error => error.file === 'registration' && error.row !== undefined).length;
  const details = result.errors
    .filter(error => error.row === undefined || error.file === 'rooms')
    .map(error => (error.row === undefined ? error.message : `Dòng ${error.row} (tệp phòng): ${error.message}`));
  const listed = details.slice(0, MAX_LISTED_ERRORS).join(' ');
  const more = details.length > MAX_LISTED_ERRORS ? ` Còn ${details.length - MAX_LISTED_ERRORS} lỗi khác.` : '';
  const blocked = blockedRows > 0 ? ` ${blockedRows} dòng đăng ký bị chặn.` : '';
  return `${listed}${more}${blocked} Vui lòng sửa tệp rồi tải lại.`.trim();
}

/** Bảng xem trước dữ liệu sau khi tải tệp, kèm ghi chú và nút "Xác nhận nhập". */
export default function ImportPreview({ result, busy, confirmed, onConfirm }: {
  result: ImportResult; busy: boolean; confirmed: boolean; onConfirm: () => void;
}) {
  const { summary } = result;
  return <Panel title="Xem trước dữ liệu"
    actions={<Button variant="primary" disabled={!result.can_use || busy || confirmed} onClick={onConfirm}>
      {confirmed ? 'Đã nhập' : 'Xác nhận nhập'}
    </Button>}>
    {result.preview.length > 0 && <DataTable caption="Xem trước các dòng đăng ký thi" columns={columns} rows={result.preview} getRowKey={row => String(row.row)} />}
    <div className="mt-4 grid gap-3">
      {result.can_use && <p className="text-[13px] text-ink-subtle">
        Dữ liệu hợp lệ: {summary.students.toLocaleString('vi-VN')} sinh viên · {summary.subjects} môn · {summary.enrollments.toLocaleString('vi-VN')} lượt đăng ký.
      </p>}
      {result.warnings.length > 0 && <Alert tone="info">{result.warnings.map(warning => warning.message).join(' ')}</Alert>}
      {!result.can_use && <Alert tone="danger">{errorMessage(result)}</Alert>}
      {confirmed && <Alert tone="success">Đã dùng dữ liệu vừa nhập làm bộ dữ liệu hiện hành.</Alert>}
    </div>
  </Panel>;
}

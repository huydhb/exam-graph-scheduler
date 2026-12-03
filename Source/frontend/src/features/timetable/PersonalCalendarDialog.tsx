import { Download, QrCode } from 'lucide-react';
import { QRCodeSVG } from 'qrcode.react';
import { useEffect, useRef } from 'react';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import { downloadIcs, qrLink } from './ics';
import type { StudentSchedule } from './types';

/** Hộp thoại "Thêm lịch thi cá nhân": tải file .ics và hiện mã QR mở trang tra cứu trên điện thoại. */
export default function PersonalCalendarDialog({ schedule, slotsPerDay, open, onClose }: {
  schedule: StudentSchedule; slotsPerDay: number; open: boolean; onClose: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const qrBox = useRef<HTMLDivElement>(null);
  const link = qrLink(schedule.mssv);

  useEffect(() => {
    const element = dialog.current;
    if (!element) return;
    if (open && !element.open) element.showModal();
    if (!open && element.open) element.close();
  }, [open]);

  function downloadQr() {
    const svg = qrBox.current?.querySelector('svg');
    if (!svg) return;
    const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)], { type: 'image/svg+xml' }));
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = `qr-lich-thi-${schedule.mssv}.svg`;
    anchor.click();
    URL.revokeObjectURL(url);
  }

  return <dialog ref={dialog} onClose={onClose} onClick={event => { if (event.target === dialog.current) onClose(); }} aria-labelledby="personal-calendar-title"
    className="m-auto w-[min(560px,calc(100vw-32px))] rounded-panel border border-line bg-white p-0 text-ink shadow-xl backdrop:bg-ink/40">
    <div className="grid gap-4 p-5">
      <div className="flex items-start justify-between gap-3">
        <h2 id="personal-calendar-title" className="text-[19px] font-semibold tracking-tight">Thêm lịch thi cá nhân</h2>
        <Button compact onClick={onClose}>Đóng</Button>
      </div>
      <div className="flex gap-4">
        <div ref={qrBox} className="grid size-24 shrink-0 place-items-center rounded-lg border border-primary/30 bg-primary-soft/40 p-2">
          {link ? <QRCodeSVG value={link} size={80} title={`Mã QR lịch thi của MSSV ${schedule.mssv}`} />
            : <span className="grid justify-items-center gap-1 text-center text-[11px] font-semibold text-ink-muted"><QrCode size={26} className="text-primary" aria-hidden="true" />Vị trí mã QR</span>}
        </div>
        <div className="grid content-start gap-1.5">
          <strong className="text-sm">MSSV {schedule.mssv}</strong>
          <span className="text-[13px] text-ink-muted">{schedule.exams.length} môn thi · Giờ Việt Nam (UTC+7)</span>
          <div className="mt-1 flex flex-wrap gap-2">
            <Button variant="primary" compact onClick={() => downloadIcs(schedule, slotsPerDay)}><Download size={14} aria-hidden="true" />Tải lịch .ics</Button>
            {link && <Button compact onClick={downloadQr}>Tải ảnh QR</Button>}
          </div>
        </div>
      </div>
      <Alert tone="info">{link ? 'Quét mã QR để mở lịch thi của sinh viên này trên điện thoại.' : 'Mã QR sẽ mở trang tra cứu khi ứng dụng có đường dẫn triển khai.'}</Alert>
      <p className="text-[13px] text-ink-subtle">Mở tệp .ics bằng Google Calendar, Outlook hoặc ứng dụng lịch trên điện thoại.</p>
    </div>
  </dialog>;
}

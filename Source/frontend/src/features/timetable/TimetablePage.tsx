import { ChevronLeft, ChevronRight, Download, Play, Search } from 'lucide-react';
import { useMemo, useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import Alert from '../../components/ui/Alert';
import { Button, ButtonLink } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import Tabs from '../../components/ui/Tabs';
import ExportToast from './ExportToast';
import { buildWeeks } from './grid';
import HeavyStudentsPanel from './HeavyStudentsPanel';
import MoveBanner from './MoveBanner';
import RoomsTab from './RoomsTab';
import ScheduleGrid from './ScheduleGrid';
import StudentLookup from './StudentLookup';
import { useTimetable } from './useTimetable';

const tabs = [
  { id: 'overview', label: 'Lịch toàn kỳ' },
  { id: 'rooms', label: 'Phân phòng' },
  { id: 'student', label: 'Lịch cá nhân' },
];

export default function TimetablePage() {
  const timetable = useTimetable();
  const { settings, schedule, notice, heavy, exported } = timetable;
  // Quét mã QR sẽ mở thẳng tab Lịch cá nhân với MSSV trong đường dẫn.
  const initialMssv = new URLSearchParams(window.location.search).get('mssv') ?? '';
  const [tab, setTab] = useState(initialMssv ? 'student' : 'overview');
  const [weekIndex, setWeekIndex] = useState(0);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const weeks = useMemo(() => {
    if (!settings || !schedule || schedule.slots.length === 0) return [];
    const lastColor = schedule.slots.reduce((max, slot) => Math.max(max, slot.color_id), 0);
    return buildWeeks(settings.start_date, settings.days_off, settings.slots_per_day, lastColor);
  }, [settings, schedule]);
  const week = weeks[Math.min(weekIndex, Math.max(weeks.length - 1, 0))];

  const hasSchedule = Boolean(schedule && schedule.slots.length > 0);
  const subjectCount = new Set(schedule?.slots.flatMap(slot => slot.allocations.map(item => item.subject_id))).size;
  const hasShortage = schedule?.slots.some(slot => slot.allocations.some(item => item.room_id === null)) ?? false;
  const activeRooms = settings?.rooms.filter(room => room.active !== false).length ?? 0;
  const description = tab === 'student' ? 'Xem các môn, phòng và giờ thi của từng sinh viên.'
    : tab === 'rooms' ? (hasShortage ? `Xem cảnh báo khi kỳ thi chỉ có ${activeRooms} phòng khả dụng.` : 'Kiểm tra sức chứa và cách tách môn đông sinh viên.')
    : exported ? 'Xuất thời khóa biểu kỳ thi sang Excel.'
    : notice.kind === 'conflict' ? 'Kiểm tra xung đột ngay khi kéo môn vào ô ca mới.'
    : notice.kind === 'moved' && heavy.length > 0 ? 'Xem cảnh báo khi đổi sang giờ khác trong cùng ngày.'
    : 'Xem thời khóa biểu theo ngày, ca và phòng thi.';

  return <>
    <PageHeader title="Lịch thi" description={description} actions={tab === 'rooms' ? <>
      {hasShortage && <ButtonLink to="/settings">Cập nhật thiết lập</ButtonLink>}
      <Button variant="primary" onClick={timetable.autoAllocateRooms} disabled={timetable.busy || !hasSchedule}><Play size={14} aria-hidden="true" />Phân phòng tự động</Button>
    </> : <>
      <Button onClick={() => setTab('student')}><Search size={15} aria-hidden="true" />Tra cứu MSSV</Button>
      <Button variant="primary" onClick={timetable.exportExcel} disabled={timetable.busy || !hasSchedule}><Download size={15} aria-hidden="true" />Xuất Excel</Button>
    </>} />
    <Tabs label="Chế độ xem lịch thi" tabs={tabs} value={tab} onChange={setTab} />

    <div id="panel-overview" role="tabpanel" aria-labelledby="tab-overview" hidden={tab !== 'overview'} className="grid gap-5">
      {timetable.loadError && <Alert tone="danger">{timetable.loadError}</Alert>}
      {!timetable.loadError && !schedule && <p role="status" className="text-sm text-ink-muted">Đang tải lịch thi…</p>}
      {schedule && settings && <>
        {hasSchedule && <MoveBanner timetable={timetable} />}
        {hasSchedule && schedule.warnings.length > 0 && (
          <Alert tone="warning">
            <strong className="block text-sm">Cảnh báo lịch thi</strong>
            <ul className="mt-1 list-disc pl-5">
              {schedule.warnings.map((warning, index) => (
                <li key={`${warning.color_id}-${index}`}>{warning.message}</li>
              ))}
            </ul>
          </Alert>
        )}
        {hasSchedule && week
          ? <Panel title={week.label} actions={<div className="flex items-center gap-2">
            {weeks.length > 1 && <>
              <Button compact aria-label="Tuần trước" disabled={weekIndex === 0} onClick={() => setWeekIndex(weekIndex - 1)}><ChevronLeft size={14} aria-hidden="true" /></Button>
              <Button compact aria-label="Tuần sau" disabled={weekIndex >= weeks.length - 1} onClick={() => setWeekIndex(weekIndex + 1)}><ChevronRight size={14} aria-hidden="true" /></Button>
            </>}
            <StatusBadge tone="info">{subjectCount} môn · {schedule.slots.length} ca</StatusBadge>
          </div>}>
            <ScheduleGrid week={week} settings={settings} allocationsByColor={timetable.allocationsByColor} subjectNames={timetable.subjectNames}
              selectedId={selectedId} attempt={timetable.attempt} disabled={timetable.busy} onSelect={setSelectedId} onMove={timetable.move} />
            {selectedId && <p className="mt-3 text-[13px] text-ink-muted">Đã chọn {selectedId}. Bấm vào ô ngày và ca muốn chuyển tới, hoặc bấm lại thẻ để bỏ chọn.</p>}
          </Panel>
          : <Alert tone="info">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <span>Chưa có lịch thi. Hãy chạy thuật toán tô màu rồi quay lại trang này.</span>
              <ButtonLink to="/graph" variant="primary" compact>Sang trang Đồ thị</ButtonLink>
            </div>
          </Alert>}
        <HeavyStudentsPanel heavy={heavy} schedule={schedule} subjectNames={timetable.subjectNames} />
      </>}
    </div>

    <div id="panel-rooms" role="tabpanel" aria-labelledby="tab-rooms" hidden={tab !== 'rooms'}>
      <RoomsTab timetable={timetable} nameOf={id => timetable.subjectNames.get(id) ?? id} />
    </div>
    <div id="panel-student" role="tabpanel" aria-labelledby="tab-student" hidden={tab !== 'student'}><StudentLookup initialMssv={initialMssv} /></div>
    <ExportToast info={exported} onDismiss={timetable.dismissExport} />
  </>;
}

import { useCallback, useEffect, useMemo, useState } from 'react';
import { fetchSettings, fetchSubjects } from '../exam-settings/api';
import { examDate } from '../exam-settings/calendar';
import type { ExamSettings, SubjectOption } from '../exam-settings/types';
import { allocateRooms, exportSchedule, fetchSchedule, moveSubject } from './api';
import type { MoveAttempt } from './ScheduleGrid';
import type { Conflict, ExportInfo, HeavyStudent, Schedule, ScheduleAllocation } from './types';

export type Notice =
  | { kind: 'idle' }
  | { kind: 'conflict'; subject_id: string; to_color: number; conflicts: Conflict[] }
  | { kind: 'moved'; subject_id: string; to_color: number }
  | { kind: 'error'; message: string };

/** Dữ liệu và thao tác của tab "Lịch toàn kỳ": tải lịch, kéo đổi ca có kiểm tra trùng, xuất Excel. */
export function useTimetable() {
  const [settings, setSettings] = useState<ExamSettings | null>(null);
  const [schedule, setSchedule] = useState<Schedule | null>(null);
  const [subjects, setSubjects] = useState<SubjectOption[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<Notice>({ kind: 'idle' });
  const [attempt, setAttempt] = useState<MoveAttempt | null>(null);
  const [heavy, setHeavy] = useState<HeavyStudent[]>([]);
  const [exported, setExported] = useState<ExportInfo | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([fetchSettings(), fetchSchedule(), fetchSubjects()])
      .then(([nextSettings, nextSchedule, nextSubjects]) => {
        if (cancelled) return;
        setSettings(nextSettings);
        setSchedule(nextSchedule);
        setSubjects(nextSubjects);
        setHeavy(nextSchedule.heavy_students ?? []);
      })
      .catch(reason => { if (!cancelled) setLoadError(reason instanceof Error ? reason.message : 'Không tải được lịch thi.'); });
    return () => { cancelled = true; };
  }, []);

  const allocationsByColor = useMemo(() => {
    const map = new Map<number, ScheduleAllocation[]>();
    for (const slot of schedule?.slots ?? []) map.set(slot.color_id, slot.allocations);
    return map;
  }, [schedule]);
  const subjectNames = useMemo(() => new Map(subjects.map(item => [item.subject_id, item.subject_name])), [subjects]);

  const currentColor = useCallback((subjectId: string): number | null => {
    for (const [color, list] of allocationsByColor) if (list.some(item => item.subject_id === subjectId)) return color;
    return null;
  }, [allocationsByColor]);

  const slotText = useCallback((colorId: number): string => {
    if (!settings) return '';
    const perDay = settings.slots_per_day;
    const date = examDate(settings.start_date, settings.days_off, Math.floor(colorId / perDay));
    const [year, month, day] = (date ?? '').split('-');
    return `Ca ${(colorId % perDay) + 1} · ${day}/${month}/${year}`;
  }, [settings]);

  async function move(subjectId: string, toColor: number) {
    if (busy || currentColor(subjectId) === toColor) return;
    setBusy(true);
    setAttempt(null);
    try {
      const probe = await moveSubject({ subject_id: subjectId, to_color: toColor, dry_run: true, force: false });
      if (!probe.ok) {
        setAttempt({ subject_id: subjectId, to_color: toColor });
        setNotice({ kind: 'conflict', subject_id: subjectId, to_color: toColor, conflicts: probe.conflicts });
        return;
      }
      const applied = await moveSubject({ subject_id: subjectId, to_color: toColor, dry_run: false, force: false });
      const refreshed = await fetchSchedule();
      setSchedule(refreshed);
      setHeavy(applied.heavy_students ?? refreshed.heavy_students ?? []);
      setNotice({ kind: 'moved', subject_id: subjectId, to_color: toColor });
    } catch (reason) {
      setNotice({ kind: 'error', message: reason instanceof Error ? reason.message : 'Không thể đổi ca.' });
    } finally {
      setBusy(false);
    }
  }

  async function autoAllocateRooms() {
    setBusy(true);
    try {
      const next = await allocateRooms();
      setSchedule(next);
      setHeavy(next.heavy_students ?? []);
      setNotice({ kind: 'idle' });
    } catch (reason) {
      setNotice({ kind: 'error', message: reason instanceof Error ? reason.message : 'Không thể phân phòng.' });
    } finally {
      setBusy(false);
    }
  }

  async function exportExcel() {
    setBusy(true);
    try {
      const info = await exportSchedule();
      // Backend có thể không trả số môn; khi đó đếm từ lịch đang hiển thị.
      setExported({ ...info, subjects: info.subjects || new Set(schedule?.slots.flatMap(slot => slot.allocations.map(item => item.subject_id))).size });
    } catch (reason) {
      setNotice({ kind: 'error', message: reason instanceof Error ? reason.message : 'Không thể xuất lịch thi.' });
    } finally {
      setBusy(false);
    }
  }

  return {
    settings, schedule, subjectNames, allocationsByColor, loadError, busy, notice, attempt, heavy, exported,
    currentColor, slotText, move, autoAllocateRooms, exportExcel, dismissExport: () => setExported(null),
  };
}

export type Timetable = ReturnType<typeof useTimetable>;

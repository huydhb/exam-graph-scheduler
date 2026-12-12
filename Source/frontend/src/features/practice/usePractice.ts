import { useEffect, useMemo, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import { fetchSettings } from '../exam-settings/api';
import { autoCompletePractice, checkFeasibility, fetchGraph, requestHint, savePracticeSchedule, validateAssignment } from './api';
import type { Assignment, GraphData, HintResult, SavePracticeResult, ValidationResult } from './types';

export const MIN_K = 2;
export const MAX_K = 20;

/** Nội dung ô "Trợ giúp xếp lịch" / "Kết quả kiểm tra" dưới bảng xếp ca. */
export type Panel =
  | { kind: 'help' }
  | { kind: 'result'; tone: 'success' | 'danger' | 'warning'; title: string; text: string }
  | { kind: 'hint'; hint: HintResult }
  | { kind: 'unknown'; reason: string; lowerBound: number | null };

const HELP: Panel = { kind: 'help' };

/** Trạng thái và thao tác của trang Tự xếp lịch: thả môn vào ca, hoàn tác, kiểm tra, gợi ý. */
export function usePractice() {
  const { dataset } = useActiveDataset();
  const [graph, setGraph] = useState<GraphData | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [k, setK] = useState(3);
  const [fixedMap, setFixedMap] = useState<Record<string, number>>({});
  const [assignment, setAssignment] = useState<Assignment>({});
  const [history, setHistory] = useState<Assignment[]>([]);
  const [validation, setValidation] = useState<ValidationResult | null>(null);
  const [panel, setPanel] = useState<Panel>(HELP);
  const [lastPlaced, setLastPlaced] = useState<string | null>(null);
  const [savedRun, setSavedRun] = useState<SavePracticeResult | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let cancelled = false;
    Promise.all([fetchGraph(), fetchSettings()])
      .then(([data, settings]) => {
        if (cancelled) return;
        const locks = Object.fromEntries(settings.fixed_assignments.map(item => [item.subject_id, item.color_id]));
        const computedMinK = Math.max(MIN_K, ...Object.values(locks).map(c => c + 1));
        setGraph(data);
        setFixedMap(locks);
        setAssignment(locks);
        setK(Math.max(computedMinK, Math.min(Math.max(settings.max_slots, MIN_K), MAX_K)));
      })
      .catch(reason => { if (!cancelled) setLoadError(reason instanceof Error ? reason.message : 'Không tải được đồ thị.'); });
    return () => { cancelled = true; };
  }, []);

  const fixedIds = useMemo(() => new Set(Object.keys(fixedMap)), [fixedMap]);
  const minK = useMemo(() => Math.max(MIN_K, ...Object.values(fixedMap).map(c => c + 1)), [fixedMap]);
  const nodes = graph?.nodes ?? [];
  const byId = useMemo(() => new Map(nodes.map(node => [node.id, node])), [nodes]);
  const unassigned = nodes.filter(node => assignment[node.id] === undefined);
  const conflictIds = useMemo(() => new Set((validation?.conflicts ?? []).flatMap(item => [item.a, item.b])), [validation]);
  const canSave = nodes.length > 0 && unassigned.length === 0 && conflictIds.size === 0
    && Object.values(assignment).every(color => color < k);

  /** Áp dụng lịch mới: lưu bước cũ để hoàn tác, rồi kiểm tra xung đột ngay (đánh dấu ngay khi thả). */
  async function commit(next: Assignment, placed: string | null, overrideK?: number) {
    const activeK = overrideK ?? k;
    setHistory(list => [...list, assignment]);
    setAssignment(next);
    setLastPlaced(placed);
    setSavedRun(null);
    setBusy(true);
    try {
      const result = await validateAssignment(next, activeK);
      setValidation(result);
      const first = result.conflicts[0];
      if (!first) { setPanel(HELP); return; }
      const [a, b] = placed && (first.b === placed) ? [first.b, first.a] : [first.a, first.b];
      const more = result.conflicts.length > 1 ? ` Còn ${result.conflicts.length - 1} xung đột khác.` : '';
      setPanel({ kind: 'result', tone: 'danger', title: `Xung đột ${a} – ${b}`, text: `Hai môn có ${first.student_count} sinh viên chung. Kéo ${a} sang ca khác hoặc hoàn tác.${more}` });
    } catch (reason) {
      setPanel({ kind: 'result', tone: 'danger', title: 'Không kiểm tra được', text: reason instanceof Error ? reason.message : 'Lỗi không xác định.' });
    } finally {
      setBusy(false);
    }
  }

  /** `color = null` đưa môn về danh sách chưa xếp. */
  function place(subjectId: string, color: number | null) {
    if (fixedIds.has(subjectId)) return;
    if (assignment[subjectId] === (color ?? undefined)) return;
    const next = { ...assignment };
    if (color === null) delete next[subjectId]; else next[subjectId] = color;
    void commit(next, color === null ? null : subjectId);
  }

  function undo() {
    const previous = history[history.length - 1];
    if (!previous) return;
    const neededK = Math.max(k, minK, ...Object.values(previous).map(color => color + 1));
    setHistory(list => list.slice(0, -1));
    setAssignment(previous);
    if (neededK > k) setK(neededK);
    setLastPlaced(null);
    setSavedRun(null);
    setPanel(HELP);
    void validateAssignment(previous, neededK).then(setValidation).catch(() => setValidation(null));
  }

  function reset() {
    const changed = JSON.stringify(assignment) !== JSON.stringify(fixedMap);
    if (changed) setHistory(list => [...list, assignment]);
    setAssignment({ ...fixedMap });
    setValidation(null);
    setLastPlaced(null);
    setSavedRun(null);
    setPanel(HELP);
  }

  function changeK(next: number) {
    const clamped = Math.max(next, minK);
    setK(clamped);
    const kept = Object.fromEntries(
      Object.entries(assignment).filter(([id, color]) => fixedIds.has(id) || color < clamped),
    );
    if (Object.keys(kept).length !== Object.keys(assignment).length) {
      setHistory(list => [...list, assignment]);
      setAssignment(kept);
      setSavedRun(null);
      void validateAssignment(kept, clamped).then(setValidation).catch(() => setValidation(null));
    }
    setPanel(HELP);
  }

  /** Nút "Kiểm tra": xung đột, đã xếp đủ chưa, và còn xếp được trong K ca không. */
  async function check() {
    setBusy(true);
    try {
      const result = await validateAssignment(assignment, k);
      setValidation(result);
      if (result.conflicts.length > 0) {
        const first = result.conflicts[0];
        setPanel({ kind: 'result', tone: 'danger', title: `Xung đột ${first.a} – ${first.b}`, text: `Hai môn có ${first.student_count} sinh viên chung. Kéo một môn sang ca khác hoặc hoàn tác.` });
        return;
      }
      if (result.unassigned.length === 0) {
        const used = new Set(Object.values(assignment)).size;
        setPanel({ kind: 'result', tone: 'success', title: `Được · Xếp được trong ${used} ca`, text: `Đã xếp đủ ${nodes.length} môn. Số cạnh xung đột cùng ca bằng 0.` });
        return;
      }
      const hasUserPlacements = Object.keys(assignment).some(id => !fixedIds.has(id));
      const feasibility = await checkFeasibility(assignment, k, hasUserPlacements, dataset.id);
      if (feasibility.result === 'yes') {
        setPanel({ kind: 'result', tone: 'success', title: `Được · Xếp được trong ${k} ca`, text: `Còn ${result.unassigned.length} môn chưa xếp. ${feasibility.reason}` });
      } else if (feasibility.result === 'no') {
        setPanel({ kind: 'result', tone: 'danger', title: `Không · Không thể xếp trong ${k} ca`, text: feasibility.reason });
      } else {
        setPanel({ kind: 'unknown', reason: feasibility.reason, lowerBound: feasibility.clique.length || null });
      }
    } catch (reason) {
      setPanel({ kind: 'result', tone: 'danger', title: 'Không kiểm tra được', text: reason instanceof Error ? reason.message : 'Lỗi không xác định.' });
    } finally {
      setBusy(false);
    }
  }

  async function hint() {
    setBusy(true);
    try {
      setPanel({ kind: 'hint', hint: await requestHint(assignment, k) });
    } catch (reason) {
      setPanel({ kind: 'result', tone: 'danger', title: 'Không lấy được gợi ý', text: reason instanceof Error ? reason.message : 'Lỗi không xác định.' });
    } finally {
      setBusy(false);
    }
  }

  function applyHint() {
    if (panel.kind !== 'hint' || panel.hint.actions.length === 0) return;
    const next = { ...assignment };
    for (const action of panel.hint.actions) {
      next[action.subject_id] = action.to_color;
    }
    const neededK = Math.max(k, ...panel.hint.actions.map(action => action.to_color + 1));
    if (neededK > k) setK(neededK);
    const lastAction = panel.hint.actions[panel.hint.actions.length - 1];
    void commit(next, lastAction.subject_id, neededK);
  }

  async function autoComplete() {
    setBusy(true);
    setSavedRun(null);
    try {
      const res = await autoCompletePractice(assignment);
      const maxSlot = Math.max(k, minK, ...Object.values(res.assignment).map(color => color + 1));
      const exceeded = maxSlot > k;
      setHistory(list => [...list, assignment]);
      setAssignment(res.assignment);
      setLastPlaced(null);
      if (exceeded) setK(maxSlot);
      const result = await validateAssignment(res.assignment, maxSlot);
      setValidation(result);
      setPanel({
        kind: 'result',
        tone: exceeded ? 'warning' : 'success',
        title: `Đã xếp tự động (${res.colors_used} ca)`,
        text: exceeded
          ? `DSATUR cần tới ${maxSlot} ca, vượt giới hạn ${k} ca đang chọn.`
          : `DSATUR đã điền đủ ${nodes.length} môn với ${result.conflicts.length} xung đột.`,
      });
    } catch (reason) {
      setPanel({ kind: 'result', tone: 'danger', title: 'Không thể xếp tự động', text: reason instanceof Error ? reason.message : 'Lỗi không xác định.' });
    } finally {
      setBusy(false);
    }
  }

  async function saveSchedule() {
    if (!canSave) return;
    setBusy(true);
    try {
      const saved = await savePracticeSchedule(assignment);
      setSavedRun(saved);
      setPanel({
        kind: 'result',
        tone: saved.metrics.is_valid ? 'success' : 'warning',
        title: `Đã lưu lịch tự xếp (${saved.metrics.colors_used} ca)`,
        text: saved.metrics.is_valid
          ? 'Lịch đã được phân phòng và đặt làm lịch thi hiện hành.'
          : 'Lịch đã được lưu làm lịch hiện hành, nhưng vượt giới hạn số ca tối đa trong Thiết lập kỳ thi.',
      });
    } catch (reason) {
      setPanel({ kind: 'result', tone: 'danger', title: 'Không thể lưu lịch thi', text: reason instanceof Error ? reason.message : 'Lỗi không xác định.' });
    } finally {
      setBusy(false);
    }
  }

  return {
    graph, loadError, k, minK, assignment, fixedIds, unassigned, byId, conflictIds, validation, panel, lastPlaced, savedRun, canSave, busy,
    canUndo: history.length > 0, closePanel: () => setPanel(HELP), place, undo, reset, changeK, check, hint, applyHint, autoComplete, saveSchedule,
  };
}

export type Practice = ReturnType<typeof usePractice>;

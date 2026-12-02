import { useEffect, useMemo, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import { fetchSettings } from '../exam-settings/api';
import { checkFeasibility, fetchGraph, requestHint, validateAssignment } from './api';
import type { Assignment, GraphData, HintResult, ValidationResult } from './types';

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
  const [assignment, setAssignment] = useState<Assignment>({});
  const [history, setHistory] = useState<Assignment[]>([]);
  const [validation, setValidation] = useState<ValidationResult | null>(null);
  const [panel, setPanel] = useState<Panel>(HELP);
  const [lastPlaced, setLastPlaced] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let cancelled = false;
    Promise.all([fetchGraph(), fetchSettings()])
      .then(([data, settings]) => {
        if (cancelled) return;
        setGraph(data);
        setK(Math.min(Math.max(settings.max_slots, MIN_K), MAX_K));
      })
      .catch(reason => { if (!cancelled) setLoadError(reason instanceof Error ? reason.message : 'Không tải được đồ thị.'); });
    return () => { cancelled = true; };
  }, []);

  const nodes = graph?.nodes ?? [];
  const byId = useMemo(() => new Map(nodes.map(node => [node.id, node])), [nodes]);
  const unassigned = nodes.filter(node => assignment[node.id] === undefined);
  const conflictIds = useMemo(() => new Set((validation?.conflicts ?? []).flatMap(item => [item.a, item.b])), [validation]);

  /** Áp dụng lịch mới: lưu bước cũ để hoàn tác, rồi kiểm tra xung đột ngay (đánh dấu ngay khi thả). */
  async function commit(next: Assignment, placed: string | null) {
    setHistory(list => [...list, assignment]);
    setAssignment(next);
    setLastPlaced(placed);
    setBusy(true);
    try {
      const result = await validateAssignment(next, k);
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
    if (assignment[subjectId] === (color ?? undefined)) return;
    const next = { ...assignment };
    if (color === null) delete next[subjectId]; else next[subjectId] = color;
    void commit(next, color === null ? null : subjectId);
  }

  function undo() {
    const previous = history[history.length - 1];
    if (!previous) return;
    setHistory(list => list.slice(0, -1));
    setAssignment(previous);
    setLastPlaced(null);
    setPanel(HELP);
    void validateAssignment(previous, k).then(setValidation).catch(() => setValidation(null));
  }

  function reset() {
    setHistory(list => (Object.keys(assignment).length > 0 ? [...list, assignment] : list));
    setAssignment({});
    setValidation(null);
    setLastPlaced(null);
    setPanel(HELP);
  }

  function changeK(next: number) {
    setK(next);
    const kept = Object.fromEntries(Object.entries(assignment).filter(([, color]) => color < next));
    if (Object.keys(kept).length !== Object.keys(assignment).length) {
      setHistory(list => [...list, assignment]);
      setAssignment(kept);
      void validateAssignment(kept, next).then(setValidation).catch(() => setValidation(null));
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
        const used = Math.max(...Object.values(assignment)) + 1;
        setPanel({ kind: 'result', tone: 'success', title: `Được · Xếp được trong ${used} ca`, text: `Đã xếp đủ ${nodes.length} môn. Số cạnh xung đột cùng ca bằng 0.` });
        return;
      }
      const feasibility = await checkFeasibility(assignment, k, Object.keys(assignment).length > 0, dataset.id);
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

  /** Nút "Áp dụng gợi ý": chạy lần lượt các `actions`. */
  function applyHint() {
    if (panel.kind !== 'hint' || panel.hint.actions.length === 0) return;
    const next = { ...assignment };
    for (const action of panel.hint.actions) next[action.subject_id] = action.to_color;
    void commit(next, panel.hint.actions[panel.hint.actions.length - 1].subject_id);
  }

  return {
    graph, loadError, k, assignment, unassigned, byId, conflictIds, validation, panel, lastPlaced, busy,
    canUndo: history.length > 0, closePanel: () => setPanel(HELP), place, undo, reset, changeK, check, hint, applyHint,
  };
}

export type Practice = ReturnType<typeof usePractice>;

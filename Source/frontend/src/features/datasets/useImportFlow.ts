import { useCallback, useRef, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import { activateDataset, importDataset } from './api';
import type { ImportResult } from './types';

/** Trạng thái của tab "Nhập tệp": chọn tệp → kiểm tra → xem trước → xác nhận. */
export function useImportFlow() {
  const { dataset, setDataset } = useActiveDataset();
  const [registration, setRegistration] = useState<File | null>(null);
  const [rooms, setRooms] = useState<File | null>(null);
  const [result, setResult] = useState<ImportResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [confirmed, setConfirmed] = useState(false);
  const latestRequest = useRef(0);

  const analyze = useCallback(async (registrationFile: File, roomsFile: File | null) => {
    const requestId = ++latestRequest.current;
    setBusy(true);
    setError(null);
    setConfirmed(false);
    try {
      const next = await importDataset(registrationFile, roomsFile);
      if (requestId === latestRequest.current) setResult(next);
    } catch (reason) {
      if (requestId !== latestRequest.current) return;
      setResult(null);
      setError(reason instanceof Error ? reason.message : 'Không thể đọc tệp.');
    } finally {
      if (requestId === latestRequest.current) setBusy(false);
    }
  }, []);

  function chooseRegistration(file: File) {
    setRegistration(file);
    void analyze(file, rooms);
  }

  function chooseRooms(file: File) {
    setRooms(file);
    if (registration) void analyze(registration, file);
  }

  async function confirm() {
    if (!result?.can_use) return;
    setBusy(true);
    setError(null);
    try {
      await activateDataset(result.dataset_id);
      setDataset({
        id: result.dataset_id,
        name: 'Bộ tải lên',
        subjects: result.summary.subjects,
        students: result.summary.students,
        rooms: result.summary.rooms || dataset.rooms,
      });
      setConfirmed(true);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Không thể lưu bộ dữ liệu.');
    } finally {
      setBusy(false);
    }
  }

  const stage: 'empty' | 'valid' | 'invalid' = !result ? 'empty' : result.can_use ? 'valid' : 'invalid';
  return { registration, rooms, result, busy, error, confirmed, stage, chooseRegistration, chooseRooms, confirm };
}

export type ImportFlow = ReturnType<typeof useImportFlow>;

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { fetchLowerBound } from './api';
import type { LowerBound } from './types';

export interface UseLowerBoundOptions {
  datasetId: string;
  enabled?: boolean;
}

export interface UseLowerBoundResult {
  isOpen: boolean;
  data: LowerBound | null;
  activeClique: readonly string[];
  loading: boolean;
  error: string | null;
  open: () => void;
  close: () => void;
  toggle: () => void;
  retry: () => void;
}

const EMPTY_CLIQUE: readonly string[] = [];

/**
 * Hook quản lý bật/tắt phân tích cận dưới clique (F13), cache trong phiên theo `datasetId`
 * và hủy yêu cầu cũ khi đổi bộ dữ liệu để tránh rò rỉ clique của đồ thị trước đó.
 */
export function useLowerBound({
  datasetId,
  enabled = true,
}: UseLowerBoundOptions): UseLowerBoundResult {
  const [isOpen, setIsOpen] = useState(false);
  const [entry, setEntry] = useState<{ datasetId: string; data: LowerBound } | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [reloadTick, setReloadTick] = useState(0);
  const cacheRef = useRef<Map<string, LowerBound>>(new Map());

  const data = entry && entry.datasetId === datasetId ? entry.data : null;

  useEffect(() => {
    if (!enabled) {
      setIsOpen(false);
      setLoading(false);
      setError(null);
      return;
    }
    if (!isOpen) {
      setLoading(false);
      return;
    }

    const cached = cacheRef.current.get(datasetId);
    if (cached) {
      setEntry({ datasetId, data: cached });
      setError(null);
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    fetchLowerBound(datasetId)
      .then(result => {
        if (cancelled) return;
        cacheRef.current.set(datasetId, result);
        setEntry({ datasetId, data: result });
        setLoading(false);
      })
      .catch(reason => {
        if (cancelled) return;
        setEntry(prev => (prev && prev.datasetId === datasetId ? null : prev));
        setError(
          reason instanceof Error
            ? reason.message
            : 'Không tính được cận dưới clique cho bộ dữ liệu hiện tại.',
        );
        setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [datasetId, enabled, isOpen, reloadTick]);

  const open = useCallback(() => {
    if (!enabled) return;
    setIsOpen(true);
  }, [enabled]);

  const close = useCallback(() => {
    setIsOpen(false);
  }, []);

  const toggle = useCallback(() => {
    if (!enabled) return;
    setIsOpen(prev => !prev);
  }, [enabled]);

  const retry = useCallback(() => {
    cacheRef.current.delete(datasetId);
    setError(null);
    setReloadTick(t => t + 1);
  }, [datasetId]);

  const activeClique = useMemo<readonly string[]>(
    () => (isOpen && data ? data.clique : EMPTY_CLIQUE),
    [isOpen, data],
  );

  return {
    isOpen,
    data,
    activeClique,
    loading,
    error,
    open,
    close,
    toggle,
    retry,
  };
}

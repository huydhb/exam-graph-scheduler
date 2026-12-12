import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { fetchActiveDataset } from '../../features/datasets/api';
import { USE_MOCK } from '../../services/apiMode';

/** Bộ dữ liệu đang dùng cho toàn ứng dụng (hiện ở thanh trên và trang Dữ liệu). */
export interface ActiveDataset {
  id: string;
  name: string;
  subjects: number;
  students: number;
  rooms: number;
}

/** Giá trị mặc định cho chế độ mock hoặc khi chưa tải xong từ backend. */
export const defaultDataset: ActiveDataset = { id: 'small', name: 'Bộ Nhỏ', subjects: 10, students: 312, rooms: 6 };

interface ActiveDatasetValue { dataset: ActiveDataset; ready: boolean; setDataset: (dataset: ActiveDataset) => void }

const ActiveDatasetContext = createContext<ActiveDatasetValue | null>(null);

export function ActiveDatasetProvider({ children }: { children: ReactNode }) {
  const [dataset, setDataset] = useState<ActiveDataset>(defaultDataset);
  const [ready, setReady] = useState(USE_MOCK);

  useEffect(() => {
    if (USE_MOCK) return;
    let cancelled = false;
    fetchActiveDataset()
      .then(info => {
        if (cancelled) return;
        setDataset({ id: info.dataset_id, name: info.name, subjects: info.subjects, students: info.students, rooms: info.rooms });
      })
      .catch(() => { /* giữ giá trị mặc định nếu backend chưa sẵn sàng */ })
      .finally(() => { if (!cancelled) setReady(true); });
    return () => { cancelled = true; };
  }, []);

  const value = useMemo(() => ({ dataset, ready, setDataset }), [dataset, ready]);
  return <ActiveDatasetContext.Provider value={value}>{children}</ActiveDatasetContext.Provider>;
}

export function useActiveDataset(): ActiveDatasetValue {
  const value = useContext(ActiveDatasetContext);
  if (!value) throw new Error('useActiveDataset phải nằm trong ActiveDatasetProvider.');
  return value;
}

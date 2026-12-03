import { createContext, useContext, useMemo, useState, type ReactNode } from 'react';

/** Bộ dữ liệu đang dùng cho toàn ứng dụng (hiện ở thanh trên và trang Dữ liệu). */
export interface ActiveDataset {
  id: string;
  name: string;
  subjects: number;
  students: number;
  rooms: number;
}

/** Giá trị mặc định cho tới khi nối API: bộ Nhỏ, khớp màn Figma. */
export const defaultDataset: ActiveDataset = { id: 'small', name: 'Bộ Nhỏ', subjects: 10, students: 312, rooms: 6 };

interface ActiveDatasetValue { dataset: ActiveDataset; setDataset: (dataset: ActiveDataset) => void }

const ActiveDatasetContext = createContext<ActiveDatasetValue | null>(null);

export function ActiveDatasetProvider({ children }: { children: ReactNode }) {
  const [dataset, setDataset] = useState<ActiveDataset>(defaultDataset);
  const value = useMemo(() => ({ dataset, setDataset }), [dataset]);
  return <ActiveDatasetContext.Provider value={value}>{children}</ActiveDatasetContext.Provider>;
}

export function useActiveDataset(): ActiveDatasetValue {
  const value = useContext(ActiveDatasetContext);
  if (!value) throw new Error('useActiveDataset phải nằm trong ActiveDatasetProvider.');
  return value;
}

import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockSamples } from './mockData';
import { mockImport } from './mockImport';
import type { ActiveDatasetInfo, ImportResult, SampleDataset } from './types';

/** F01: gửi tệp đăng ký thi (và tệp phòng nếu có) để kiểm tra, chưa lưu làm bộ hiện hành. */
export async function importDataset(registration: File, rooms: File | null): Promise<ImportResult> {
  if (USE_MOCK) return mockImport(registration, rooms);
  const form = new FormData();
  form.append('file', registration);
  if (rooms) form.append('rooms_file', rooms);
  return requestJson<ImportResult>('/api/datasets/import', { method: 'POST', body: form });
}

/** F10: danh sách 4 bộ dữ liệu cố định. */
export async function fetchSamples(): Promise<SampleDataset[]> {
  if (USE_MOCK) return mockSamples;
  return requestJson<SampleDataset[]>('/api/datasets/samples');
}

/** Bộ dữ liệu đang kích hoạt trên backend (cả bộ mẫu lẫn bộ tải lên). */
export async function fetchActiveDataset(): Promise<ActiveDatasetInfo> {
  if (USE_MOCK) {
    return { dataset_id: 'small', name: 'Bộ Nhỏ', source: 'sample', subjects: 10, students: 312, edges: 18, rooms: 6 };
  }
  return requestJson<ActiveDatasetInfo>('/api/datasets/active');
}

/** Đặt một bộ dữ liệu (có sẵn hoặc vừa nhập) làm bộ dữ liệu hiện hành. */
export async function activateDataset(datasetId: string): Promise<void> {
  if (USE_MOCK) return;
  await requestJson<unknown>(`/api/datasets/${encodeURIComponent(datasetId)}/activate`, { method: 'POST' });
}

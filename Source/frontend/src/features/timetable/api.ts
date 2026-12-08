import { apiUrl, requestJson, USE_MOCK } from '../../services/apiMode';
import { mockAllocateRooms, mockExport, mockMove, mockSchedule, mockStudentSchedule } from './mockApi';
import type { ExportInfo, MoveRequest, MoveResult, Schedule, StudentSchedule } from './types';

export async function fetchSchedule(): Promise<Schedule> {
  if (USE_MOCK) return mockSchedule();
  return requestJson<Schedule>('/api/schedule');
}

/** `dry_run = true` chỉ kiểm tra thử; `force = true` giữ lịch dù có xung đột (nút "Vẫn giữ"). */
export async function moveSubject(request: MoveRequest): Promise<MoveResult> {
  if (USE_MOCK) return mockMove(request);
  return requestJson<MoveResult>('/api/schedule/move', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });
}

/** Chạy lại phân phòng First-Fit Decreasing (F05) với danh sách phòng hiện tại. Endpoint này đang đề xuất, backend cần bổ sung. */
export async function allocateRooms(): Promise<Schedule> {
  if (USE_MOCK) return mockAllocateRooms();
  return requestJson<Schedule>('/api/schedule/allocate-rooms', { method: 'POST' });
}

export async function fetchStudentSchedule(mssv: string): Promise<StudentSchedule> {
  if (USE_MOCK) return mockStudentSchedule(mssv);
  return requestJson<StudentSchedule>(`/api/students/${encodeURIComponent(mssv)}/schedule`);
}

/** Tải tệp Excel lịch thi về máy; trả về tên tệp và số môn để hiện thông báo. */
export async function exportSchedule(): Promise<ExportInfo> {
  let info: ExportInfo;
  let blob: Blob;
  if (USE_MOCK) {
    ({ info, blob } = await mockExport());
  } else {
    const response = await fetch(apiUrl('/api/export/excel'));
    if (!response.ok) throw new Error(`Máy chủ trả về lỗi ${response.status}.`);
    blob = await response.blob();
    const name = /filename="?([^";]+)"?/.exec(response.headers.get('Content-Disposition') ?? '')?.[1] ?? 'lich-thi-examgraph.xlsx';
    info = { file_name: name, subjects: Number(response.headers.get('X-Subject-Count') ?? 0) };
  }
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = info.file_name;
  link.click();
  URL.revokeObjectURL(url);
  return info;
}

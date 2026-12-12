import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockGraph } from './mockData';
import { mockAutoComplete, mockFeasibility, mockHint, mockLargeFeasibility, mockSavePractice, mockValidate } from './mockPractice';
import type { Assignment, AutoCompleteResult, FeasibilityResult, GraphData, HintResult, SavePracticeResult, ValidationResult } from './types';

const post = <T>(url: string, body: unknown) => requestJson<T>(url, {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
});

/** Đồ thị xung đột của bộ dữ liệu hiện hành (môn, số sinh viên, cạnh và trọng số). */
export async function fetchGraph(): Promise<GraphData> {
  if (USE_MOCK) return mockGraph;
  return requestJson<GraphData>('/api/graph');
}

/** Kiểm tra lịch đang xếp: cặp môn trùng sinh viên cùng ca và môn chưa xếp. */
export async function validateAssignment(assignment: Assignment, k: number): Promise<ValidationResult> {
  if (USE_MOCK) return mockValidate(mockGraph, assignment);
  return post<ValidationResult>('/api/validate', { assignment, k });
}

/** "Xếp được trong K ca không?": `yes`, `no` hoặc `unknown`. */
export async function checkFeasibility(assignment: Assignment, k: number, respectCurrent = false, datasetId = 'small'): Promise<FeasibilityResult> {
  // `datasetId` chỉ dùng cho dữ liệu mẫu; backend tự biết bộ dữ liệu hiện hành.
  if (USE_MOCK) return datasetId === 'large' ? mockLargeFeasibility(k) : mockFeasibility(mockGraph, assignment, k, respectCurrent);
  return post<FeasibilityResult>('/api/feasibility', { assignment, k, respect_current: respectCurrent });
}

/** Gợi ý bước tiếp theo (một bước DSATUR trên lịch đang xếp). */
export async function requestHint(assignment: Assignment, k: number): Promise<HintResult> {
  if (USE_MOCK) return mockHint(mockGraph, assignment, k);
  return post<HintResult>('/api/hint', { assignment, k });
}

/** DSATUR điền tiếp các môn chưa xếp, giữ nguyên lịch đang xếp và khóa ca F11. */
export async function autoCompletePractice(assignment: Assignment): Promise<AutoCompleteResult> {
  if (USE_MOCK) return mockAutoComplete(mockGraph, assignment);
  return post<AutoCompleteResult>('/api/practice/auto-complete', { assignment });
}

/** Lưu lịch tự xếp hoàn chỉnh làm lịch thi hiện hành (`algorithm = 'manual'`). */
export async function savePracticeSchedule(assignment: Assignment): Promise<SavePracticeResult> {
  if (USE_MOCK) return mockSavePractice(assignment);
  return post<SavePracticeResult>('/api/practice/save', { assignment });
}

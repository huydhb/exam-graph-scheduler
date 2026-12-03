import { requestJson, USE_MOCK } from '../../services/apiMode';
import { mockConflictPairs, mockSettings, mockSubjects } from './mockData';
import type { ExamSettings, SubjectOption } from './types';

// Bản lưu tạm trong bộ nhớ khi chạy với dữ liệu mẫu, để tải lại trang trong phiên vẫn thấy giá trị đã lưu.
let mockSaved: ExamSettings = structuredClone(mockSettings);

export async function fetchSettings(): Promise<ExamSettings> {
  if (USE_MOCK) return structuredClone(mockSaved);
  return requestJson<ExamSettings>('/api/config');
}

/** Backend từ chối với `{ "detail": "..." }` khi cấu hình sai; lỗi được ném lại để hiện cho người dùng. */
export async function saveSettings(settings: ExamSettings): Promise<ExamSettings> {
  if (USE_MOCK) { mockSaved = structuredClone(settings); return structuredClone(mockSaved); }
  return requestJson<ExamSettings>('/api/config', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(settings),
  });
}

/** Các cặp môn có sinh viên chung, để kiểm tra khóa hai môn vào cùng ca. */
export async function fetchConflictPairs(): Promise<[string, string][]> {
  if (USE_MOCK) return mockConflictPairs;
  const graph = await requestJson<{ edges: { source: string; target: string }[] }>('/api/graph');
  return graph.edges.map(edge => [edge.source, edge.target]);
}

export async function fetchSubjects(): Promise<SubjectOption[]> {
  if (USE_MOCK) return mockSubjects;
  const graph = await requestJson<{ nodes: { id: string; name: string }[] }>('/api/graph');
  return graph.nodes.map(node => ({ subject_id: node.id, subject_name: node.name }));
}

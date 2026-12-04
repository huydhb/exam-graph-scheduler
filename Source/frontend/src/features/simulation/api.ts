import { requestJson, USE_MOCK } from '../../services/apiMode';
import { F04_EXAMPLE_DATASET_ID, mockAlgorithmRun } from './mockRuns';
import type { AlgorithmRun, RunRequest, SimulationAlgorithm } from './types';

export { F04_EXAMPLE_DATASET_ID };

/**
 * Lấy kết quả chạy thuật toán kèm mảng `steps` để phát lại mô phỏng (F07).
 * Frontend không tự chạy thuật toán; khi `USE_MOCK=false` sẽ gọi `POST /api/runs`.
 */
export async function runColoringAlgorithm(
  algorithm: SimulationAlgorithm,
  datasetId: string,
): Promise<AlgorithmRun> {
  if (USE_MOCK) {
    return mockAlgorithmRun(algorithm, datasetId);
  }
  const body: RunRequest = { algorithm, dataset_id: datasetId };
  return requestJson<AlgorithmRun>('/api/runs', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

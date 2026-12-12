export type AlgorithmName = 'dsatur' | 'welsh_powell' | 'manual';

/** Dữ liệu trang Tổng quan, gom từ `GET /api/graph` (đỉnh, cạnh, số thành phần liên thông) và lần chạy hiện hành. */
export interface Overview {
  subjects: number;
  edges: number;
  components: number;
  /** `null` khi chưa tô màu. */
  colors_used: number | null;
  /** `null` khi chưa chạy thuật toán hoặc backend chưa trả về tên thuật toán. */
  algorithm: AlgorithmName | null;
  nodes: { id: string; color_id: number | null }[];
  edge_list: { source: string; target: string }[];
}

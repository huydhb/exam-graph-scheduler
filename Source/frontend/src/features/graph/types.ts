import type {
  Algorithm,
  ConflictEdge,
  GraphMetrics,
  GraphResponse,
  LowerBound,
  SubjectNode,
} from '../../types';

export type { Algorithm, ConflictEdge, GraphMetrics, GraphResponse, LowerBound, SubjectNode };

export interface CliqueAnalysis {
  expectedPairs: number;
  edgeIds: string[];
  isPairwiseAdjacent: boolean;
}

export type GraphLayout = 'cose' | 'circle' | 'grid';

export type GraphSelection =
  | { kind: 'node'; id: string }
  | { kind: 'edge'; id: string; source: string; target: string; weight: number }
  | null;

/** Tham chiếu điều khiển từ bên ngoài (dùng cho thanh công cụ, trang Lịch thi và Tự xếp lịch). */
export interface GraphCanvasHandle {
  fit: () => void;
  zoomIn: () => void;
  zoomOut: () => void;
  focusNodes: (nodeIds: string[]) => void;
  /** Tô đỏ các cạnh vi phạm; gọi `highlightConflict([])` để xóa. */
  highlightConflict: (edgeIds: string[]) => void;
}

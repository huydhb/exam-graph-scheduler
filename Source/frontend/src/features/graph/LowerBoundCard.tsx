import { Crosshair, X } from 'lucide-react';
import { useMemo } from 'react';
import Alert from '../../components/ui/Alert';
import { Button } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import { slotColor, slotLabel } from '../../components/ui/slotColors';
import StatusBadge from '../../components/ui/StatusBadge';
import { analyzeClique } from './mockLowerBound';
import type { ConflictEdge, LowerBound, SubjectNode } from './types';

interface LowerBoundCardProps {
  data: LowerBound | null;
  nodes: readonly SubjectNode[];
  edges: readonly ConflictEdge[];
  loading: boolean;
  error: string | null;
  onRetry: () => void;
  onFocusClique: (nodeIds: string[]) => void;
  onSelectSubject: (subjectId: string) => void;
  onClose: () => void;
}

interface AlgorithmComparisonRow {
  id: 'dsatur' | 'welsh_powell';
  name: string;
  colors: number;
  optimal: boolean;
}

/**
 * Thẻ kết luận F13 ("Vì sao không thể ít ca hơn?"): hiển thị cận dưới clique ω(G),
 * danh sách các môn đôi một trùng sinh viên và đối chiếu trạng thái tối ưu của DSATUR / Welsh–Powell.
 */
export default function LowerBoundCard({
  data,
  nodes,
  edges,
  loading,
  error,
  onRetry,
  onFocusClique,
  onSelectSubject,
  onClose,
}: LowerBoundCardProps) {
  const nodeById = useMemo(
    () => new Map(nodes.map(node => [node.id, node])),
    [nodes],
  );

  const analysis = useMemo(
    () => (data ? analyzeClique(data.clique, edges) : null),
    [data, edges],
  );

  const hasClique = Boolean(data && data.clique.length > 0);
  const comparisons: AlgorithmComparisonRow[] = data
    ? [
        {
          id: 'dsatur',
          name: 'DSATUR',
          colors: data.dsatur_colors,
          optimal: data.dsatur_optimal,
        },
        {
          id: 'welsh_powell',
          name: 'Welsh–Powell',
          colors: data.welsh_powell_colors,
          optimal: data.welsh_powell_optimal,
        },
      ]
    : [];

  return (
    <div id="lower-bound-panel" className="min-w-0">
      <Panel
        title="Vì sao không thể ít ca hơn? (Cận dưới clique)"
        actions={
          <div className="flex flex-wrap items-center gap-2">
            {hasClique && data && (
              <Button compact onClick={() => onFocusClique(data.clique)}>
                <Crosshair size={14} aria-hidden="true" />
                Thu phóng vào clique
              </Button>
            )}
            <Button compact onClick={onClose}>
              <X size={14} aria-hidden="true" />
              Ẩn clique
            </Button>
          </div>
        }
      >
        {loading && !data && (
          <p role="status" className="text-sm text-ink-muted">
            Đang tìm clique lớn nhất để xác lập cận dưới số ca…
          </p>
        )}

        {error && !loading && (
          <Alert tone="danger">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <span>{error}</span>
              <Button compact onClick={onRetry}>
                Thử lại
              </Button>
            </div>
          </Alert>
        )}

        {data && !error && (
          <div className="grid grid-cols-1 gap-4 min-w-0">
            {data.lower_bound <= 0 || data.clique.length === 0 ? (
              <Alert tone="info">
                Đồ thị hiện chưa có môn thi nào để xác lập cận dưới clique.
              </Alert>
            ) : (
              <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[minmax(0,1.25fr)_minmax(0,1fr)]">
                <div className="grid grid-cols-1 gap-3 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="inline-flex items-baseline gap-1.5 rounded-lg border border-ink/20 bg-primary-soft px-3 py-1.5 font-mono text-sm font-bold text-ink">
                      <span>{data.is_exact ? 'ω(G) =' : 'ω(G) ≥'}</span>
                      <span className="text-base text-primary-strong">{data.lower_bound}</span>
                      <span>ca</span>
                    </span>
                    <StatusBadge tone="info">ω(G) ≤ χ(G) ≤ k</StatusBadge>
                    {analysis && (
                      <span className="text-xs text-ink-subtle">
                        {data.lower_bound >= 2
                          ? `${analysis.expectedPairs} cặp đôi một trùng sinh viên`
                          : 'Không có cạnh xung đột giữa các môn'}
                      </span>
                    )}
                  </div>

                  <p className="text-sm leading-relaxed text-ink">{data.explanation}</p>

                  {!data.is_exact && (
                    <Alert tone="warning">
                      Thuật toán tìm clique đã dừng theo giới hạn số bước. Nhóm{' '}
                      <strong className="font-mono">{data.lower_bound}</strong> môn bên dưới vẫn
                      đôi một trùng sinh viên nên cận dưới ít nhất {data.lower_bound} ca vẫn hợp
                      lệ (có thể tồn tại clique lớn hơn).
                    </Alert>
                  )}

                  <div className="min-w-0">
                    <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-subtle">
                      Nhóm môn trong clique ({data.clique.length}) — bấm để xem trên đồ thị
                    </h3>
                    <ul className="flex flex-wrap gap-1.5">
                      {data.clique.map(subjectId => {
                        const subject = nodeById.get(subjectId);
                        const colorId = subject?.color_id ?? null;
                        const slotText = colorId !== null ? slotLabel(colorId) : null;
                        const label = subject
                          ? `${subject.id} — ${subject.name}${slotText ? ` (${slotText})` : ''}`
                          : subjectId;

                        return (
                          <li key={subjectId}>
                            <button
                              type="button"
                              onClick={() => onSelectSubject(subjectId)}
                              title={label}
                              aria-label={`Xem chi tiết môn ${label}`}
                              className="inline-flex items-center gap-1.5 rounded-lg border border-ink/25 bg-white px-2.5 py-1 text-xs transition-colors hover:border-primary hover:bg-primary-soft/60"
                            >
                              <span
                                className="size-2.5 shrink-0 rounded-full border border-black/15"
                                style={{
                                  backgroundColor:
                                    colorId !== null ? slotColor(colorId) : '#e2e8f0',
                                }}
                                aria-hidden="true"
                              />
                              <span className="font-mono font-bold text-ink">{subjectId}</span>
                              {slotText && (
                                <span className="text-[11px] text-ink-muted">· {slotText}</span>
                              )}
                            </button>
                          </li>
                        );
                      })}
                    </ul>
                  </div>
                </div>

                <div className="rounded-lg border border-line bg-surface p-3.5 min-w-0">
                  <h3 className="mb-2.5 text-xs font-semibold uppercase tracking-wide text-ink-subtle">
                    Đối chiếu số ca thuật toán dùng
                  </h3>
                  <ul className="grid grid-cols-1 gap-2">
                    {comparisons.map(item => (
                      <li
                        key={item.id}
                        className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-line bg-white px-3 py-2"
                      >
                        <div className="min-w-0">
                          <span className="block text-[13px] font-semibold text-ink">
                            {item.name}
                          </span>
                          <span className="block text-[11px] text-ink-subtle">
                            {item.optimal
                              ? `Bằng cận dưới (${item.colors} = ${data.lower_bound})`
                              : `Lớn hơn cận dưới (${item.colors} > ${data.lower_bound})`}
                          </span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-sm font-bold text-ink">
                            {item.colors} ca
                          </span>
                          <StatusBadge tone={item.optimal ? 'success' : 'warning'}>
                            {item.optimal ? 'Đã tối ưu' : 'Chưa chứng minh được'}
                          </StatusBadge>
                        </div>
                      </li>
                    ))}
                  </ul>
                  <p className="mt-3 text-[11px] leading-relaxed text-ink-subtle">
                    Cận dưới ω(G) tính trên đồ thị xung đột G, chưa tính ràng buộc khóa ca cố định
                    ở mục Thiết lập (F11). Khi ω(G) &lt; k, lịch vẫn có thể đã tối ưu nhưng chưa đủ
                    bằng chứng từ clique.
                  </p>
                </div>
              </div>
            )}
          </div>
        )}
      </Panel>
    </div>
  );
}

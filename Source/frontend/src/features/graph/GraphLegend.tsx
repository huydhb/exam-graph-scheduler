import { slotColor, slotLabel } from '../../components/ui/slotColors';
import { LARGE_GRAPH_THRESHOLD, collectUsedColors } from './graphHelpers';
import type { SubjectNode } from './types';

interface GraphLegendProps {
  nodes: readonly SubjectNode[];
  showColors: boolean;
  cliqueSize?: number;
}

/** Chú giải màu ca luôn đi kèm nhãn "Ca n", dấu hiệu clique (F13) và quy ước kích thước đỉnh/cạnh (F06). */
export default function GraphLegend({ nodes, showColors, cliqueSize = 0 }: GraphLegendProps) {
  const usedColors = showColors ? collectUsedColors(nodes) : [];
  const hasUncolored = !showColors || nodes.some(node => node.color_id === null);
  const isLarge = nodes.length > LARGE_GRAPH_THRESHOLD;

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-line bg-surface px-3 py-2 text-xs text-ink-muted">
      <div className="flex flex-wrap items-center gap-x-4 gap-y-1.5">
        <span className="font-semibold text-ink">Chú giải ca:</span>
        {usedColors.map(colorId => (
          <span key={colorId} className="inline-flex items-center gap-1.5 font-medium text-ink">
            <span
              className="size-3 rounded-full border border-black/10"
              style={{ backgroundColor: slotColor(colorId) }}
              aria-hidden="true"
            />
            {slotLabel(colorId)}
          </span>
        ))}
        {hasUncolored && (
          <span className="inline-flex items-center gap-1.5 font-medium text-ink-muted">
            <span
              className="size-3 rounded-full border border-slate-400 bg-slate-200"
              aria-hidden="true"
            />
            Chưa tô
          </span>
        )}
        {cliqueSize > 0 && (
          <span className="inline-flex items-center gap-1.5 font-semibold text-ink">
            <span
              className="size-3 rounded-full border-2 border-ink bg-white ring-2 ring-primary/30"
              aria-hidden="true"
            />
            Clique (ω = {cliqueSize})
          </span>
        )}
      </div>

      <span className="text-[11px] text-ink-subtle">
        {isLarge
          ? 'Đồ thị > 100 môn: tự động ẩn nhãn cạnh; phóng to để hiện mã môn.'
          : 'Đỉnh lớn theo bậc · Cạnh dày theo số sinh viên chung'}
      </span>
    </div>
  );
}

import { Layers, Maximize2, Palette, ZoomIn, ZoomOut } from 'lucide-react';
import { Button } from '../../components/ui/Button';
import { SelectInput } from '../../components/ui/FormField';
import type { GraphLayout } from './types';

interface GraphToolbarProps {
  layout: GraphLayout;
  onLayoutChange: (layout: GraphLayout) => void;
  groupByComponent: boolean;
  onToggleGroupByComponent: () => void;
  componentCount: number;
  hasColoredNodes: boolean;
  showColors: boolean;
  onToggleShowColors: () => void;
  onZoomIn: () => void;
  onZoomOut: () => void;
  onFit: () => void;
}

/** Thanh công cụ điều khiển bố cục, phóng to/thu nhỏ, vừa khung và chế độ Xem theo cụm (F03, F06). */
export default function GraphToolbar({
  layout,
  onLayoutChange,
  groupByComponent,
  onToggleGroupByComponent,
  componentCount,
  hasColoredNodes,
  showColors,
  onToggleShowColors,
  onZoomIn,
  onZoomOut,
  onFit,
}: GraphToolbarProps) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2">
      <div className="flex flex-wrap items-center gap-2">
        <label htmlFor="graph-layout-select" className="text-[13px] font-semibold text-ink-muted">
          Bố cục
        </label>
        <div className="w-36">
          <SelectInput
            id="graph-layout-select"
            value={layout}
            onChange={event => onLayoutChange(event.target.value as GraphLayout)}
            className="h-8 text-[13px]"
          >
            <option value="cose">Tự động</option>
            <option value="circle">Vòng tròn</option>
            <option value="grid">Lưới</option>
          </SelectInput>
        </div>

        <Button
          compact
          variant={groupByComponent ? 'primary' : 'secondary'}
          aria-pressed={groupByComponent}
          onClick={onToggleGroupByComponent}
        >
          <Layers size={14} aria-hidden="true" />
          Xem theo cụm ({componentCount})
        </Button>

        {hasColoredNodes && (
          <Button
            compact
            variant={showColors ? 'primary' : 'secondary'}
            aria-pressed={showColors}
            onClick={onToggleShowColors}
          >
            <Palette size={14} aria-hidden="true" />
            {showColors ? 'Đang tô màu ca' : 'Chưa tô màu'}
          </Button>
        )}
      </div>

      <div className="flex items-center gap-1.5">
        <Button compact aria-label="Phóng to đồ thị" title="Phóng to" onClick={onZoomIn}>
          <ZoomIn size={14} aria-hidden="true" />
        </Button>
        <Button compact aria-label="Thu nhỏ đồ thị" title="Thu nhỏ" onClick={onZoomOut}>
          <ZoomOut size={14} aria-hidden="true" />
        </Button>
        <Button compact onClick={onFit}>
          <Maximize2 size={14} aria-hidden="true" />
          Vừa khung
        </Button>
      </div>
    </div>
  );
}

import { ArrowLeft } from 'lucide-react';
import { Button } from '../../components/ui/Button';
import KeyValueList from '../../components/ui/KeyValueList';
import Panel from '../../components/ui/Panel';
import { slotColor, slotLabel } from '../../components/ui/slotColors';
import StatusBadge from '../../components/ui/StatusBadge';
import { getNeighborEntries } from './graphHelpers';
import type { ConflictEdge, GraphSelection, SubjectNode } from './types';

interface GraphInspectorProps {
  nodes: readonly SubjectNode[];
  edges: readonly ConflictEdge[];
  components: readonly string[][];
  showColors: boolean;
  selection: GraphSelection;
  onSelectNode: (nodeId: string) => void;
  onClearSelection: () => void;
  onFocusCluster: (nodeIds: string[]) => void;
}

function SlotPill({ colorId, showColors }: { colorId: number | null; showColors: boolean }) {
  if (!showColors || colorId === null) {
    return <StatusBadge tone="neutral">Chưa tô</StatusBadge>;
  }
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-md px-2 py-0.5 text-[11px] font-semibold text-white"
      style={{ backgroundColor: slotColor(colorId) }}
    >
      {slotLabel(colorId)}
    </span>
  );
}

/** Khung chi tiết bên phải: hiển thị thông tin đỉnh, cạnh đang chọn hoặc danh sách cụm liên thông (F03, F06). */
export default function GraphInspector({
  nodes,
  edges,
  components,
  showColors,
  selection,
  onSelectNode,
  onClearSelection,
  onFocusCluster,
}: GraphInspectorProps) {
  const nodeById = new Map(nodes.map(node => [node.id, node]));

  if (selection?.kind === 'node') {
    const node = nodeById.get(selection.id);
    if (node) {
      const neighbors = getNeighborEntries(node.id, nodes, edges);
      const clusterIndex = components.findIndex(group => group.includes(node.id));
      return (
        <Panel
          title="Chi tiết môn thi"
          actions={
            <Button compact onClick={onClearSelection}>
              <ArrowLeft size={13} aria-hidden="true" />
              Tổng quan
            </Button>
          }
        >
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="font-mono text-base font-bold text-ink">{node.id}</span>
              <p className="text-[13px] text-ink-muted">{node.name}</p>
            </div>
            <SlotPill colorId={node.color_id} showColors={showColors} />
          </div>

          <KeyValueList
            items={[
              { label: 'Sĩ số', value: `${node.student_count.toLocaleString('vi-VN')} SV` },
              { label: 'Bậc đỉnh deg(v)', value: node.degree },
              { label: 'Thành phần liên thông', value: clusterIndex >= 0 ? `Cụm ${clusterIndex + 1}` : '—' },
              ...(node.room_ids.length > 0 ? [{ label: 'Phòng thi', value: node.room_ids.join(', ') }] : []),
            ]}
          />

          <div className="mt-4">
            <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-subtle">
              Môn trùng sinh viên ({neighbors.length})
            </h3>
            {neighbors.length === 0 ? (
              <p className="text-[13px] text-ink-muted">Đỉnh cô lập — không trùng sinh viên với môn nào.</p>
            ) : (
              <ul className="grid grid-cols-1 max-h-60 gap-1.5 overflow-y-auto pr-1">
                {neighbors.map(({ node: neighbor, weight }) => (
                  <li key={neighbor.id} className="min-w-0">
                    <button
                      type="button"
                      onClick={() => onSelectNode(neighbor.id)}
                      className="flex w-full min-w-0 items-center justify-between gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-left text-[13px] transition-colors hover:border-primary hover:bg-primary-soft/50"
                    >
                      <span className="min-w-0 truncate">
                        <span className="font-mono font-semibold text-ink">{neighbor.id}</span>{' '}
                        <span className="text-ink-muted">· {neighbor.name}</span>
                      </span>
                      <span className="shrink-0 font-semibold text-primary-strong">{weight} SV</span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </Panel>
      );
    }
  }

  if (selection?.kind === 'edge') {
    const sourceNode = nodeById.get(selection.source);
    const targetNode = nodeById.get(selection.target);
    return (
      <Panel
        title="Chi tiết cạnh xung đột"
        actions={
          <Button compact onClick={onClearSelection}>
            <ArrowLeft size={13} aria-hidden="true" />
            Tổng quan
          </Button>
        }
      >
        <p className="mb-3 text-[13px] text-ink-muted">
          Hai môn dưới đây có sinh viên học chung nên không thể xếp cùng ca thi.
        </p>
        <KeyValueList
          items={[
            { label: 'Cặp môn', value: `${selection.source} — ${selection.target}` },
            { label: 'Số sinh viên chung', value: `${selection.weight.toLocaleString('vi-VN')} SV` },
          ]}
        />
        <div className="mt-4 grid gap-2">
          {[sourceNode, targetNode].map(
            item =>
              item && (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => onSelectNode(item.id)}
                  className="flex items-center justify-between gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-left text-[13px] transition-colors hover:border-primary hover:bg-primary-soft/50"
                >
                  <span className="min-w-0 truncate">
                    <span className="font-mono font-semibold text-ink">{item.id}</span>{' '}
                    <span className="text-ink-muted">· {item.name}</span>
                  </span>
                  <SlotPill colorId={item.color_id} showColors={showColors} />
                </button>
              ),
          )}
        </div>
      </Panel>
    );
  }

  return (
    <Panel title="Khám phá mô hình">
      <p className="text-[13px] text-ink-muted">
        Bấm vào một đỉnh để xem môn trùng sinh viên, hoặc bấm vào một cạnh để xem số sinh viên chung.
      </p>

      <div className="mt-4">
        <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-subtle">
          Thành phần liên thông ({components.length})
        </h3>
        <ul className="grid grid-cols-1 max-h-64 gap-2 overflow-y-auto pr-1">
          {components.map((group, index) => (
            <li key={group.join('-')} className="min-w-0">
              <button
                type="button"
                onClick={() => onFocusCluster(group)}
                className="w-full min-w-0 overflow-hidden rounded-lg border border-line bg-surface px-3 py-2 text-left transition-colors hover:border-primary hover:bg-primary-soft/50"
              >
                <div className="flex items-center justify-between gap-2">
                  <strong className="text-[13px] font-semibold text-ink">Cụm {index + 1}</strong>
                  <StatusBadge tone={group.length === 1 ? 'neutral' : 'info'}>
                    {group.length} môn{group.length === 1 ? ' (cô lập)' : ''}
                  </StatusBadge>
                </div>
                <p className="mt-1 truncate font-mono text-[11px] text-ink-subtle">
                  {group.slice(0, 8).join(', ')}
                  {group.length > 8 ? `, +${group.length - 8}` : ''}
                </p>
              </button>
            </li>
          ))}
        </ul>
      </div>
    </Panel>
  );
}

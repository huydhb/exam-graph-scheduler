import { useCallback, useEffect, useRef, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import PageHeader from '../../components/layout/PageHeader';
import Alert from '../../components/ui/Alert';
import { Button, ButtonLink } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import { fetchGraph } from './api';
import GraphCanvas from './GraphCanvas';
import GraphInspector from './GraphInspector';
import GraphLegend from './GraphLegend';
import GraphMetricsBar from './GraphMetricsBar';
import GraphToolbar from './GraphToolbar';
import type { GraphCanvasHandle, GraphLayout, GraphResponse, GraphSelection } from './types';

const TEXT_LIST_LIMIT = 100;

export default function GraphPage() {
  const { dataset } = useActiveDataset();
  const canvasRef = useRef<GraphCanvasHandle>(null);

  const [graph, setGraph] = useState<GraphResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [reloadTick, setReloadTick] = useState(0);

  const [layout, setLayout] = useState<GraphLayout>('cose');
  const [groupByComponent, setGroupByComponent] = useState(false);
  const [showColors, setShowColors] = useState(true);
  const [selection, setSelection] = useState<GraphSelection>(null);

  useEffect(() => {
    let cancelled = false;
    setGraph(null);
    setError(null);
    setSelection(null);

    fetchGraph(dataset.id)
      .then(data => {
        if (!cancelled) setGraph(data);
      })
      .catch(reason => {
        if (!cancelled) {
          setError(reason instanceof Error ? reason.message : 'Không tải được dữ liệu đồ thị.');
        }
      });

    return () => {
      cancelled = true;
    };
  }, [dataset.id, reloadTick]);

  const handleSelectNode = useCallback((nodeId: string) => {
    setSelection({ kind: 'node', id: nodeId });
  }, []);

  const handleSelectEdge = useCallback(
    (edge: { id: string; source: string; target: string; weight: number }) => {
      setSelection({ kind: 'edge', ...edge });
    },
    [],
  );

  const handleClearSelection = useCallback(() => {
    setSelection(null);
  }, []);

  const handleFocusCluster = useCallback((nodeIds: string[]) => {
    canvasRef.current?.focusNodes(nodeIds);
  }, []);

  const hasColoredNodes = graph?.nodes.some(node => node.color_id !== null) ?? false;
  const description = graph
    ? `Đồ thị xung đột của ${dataset.name}: ${graph.metrics.vertices} môn thi, ${graph.metrics.edges} cạnh xung đột.`
    : 'Trực quan hóa đồ thị xung đột môn học và các thành phần liên thông.';

  return (
    <>
      <PageHeader
        title="Đồ thị & Mô phỏng"
        description={description}
        actions={<ButtonLink to="/datasets">Đổi bộ dữ liệu</ButtonLink>}
      />

      {error && (
        <Alert tone="danger">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span>{error}</span>
            <Button compact onClick={() => setReloadTick(t => t + 1)}>
              Thử lại
            </Button>
          </div>
        </Alert>
      )}

      {!graph && !error && (
        <p role="status" className="text-sm text-ink-muted">
          Đang tải đồ thị xung đột…
        </p>
      )}

      {graph && graph.nodes.length === 0 && (
        <Alert tone="info">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span>Chưa có dữ liệu môn thi để dựng đồ thị. Hãy nhập hoặc nạp một bộ dữ liệu trước.</span>
            <ButtonLink to="/datasets" variant="primary" compact>
              Sang trang Dữ liệu
            </ButtonLink>
          </div>
        </Alert>
      )}

      {graph && graph.nodes.length > 0 && (
        <div className="grid gap-5">
          <GraphMetricsBar metrics={graph.metrics} componentCount={graph.components.length} />

          {groupByComponent && (
            <Alert tone="info">
              Các cụm này không chung sinh viên — có thể thi song song ({graph.components.length} thành phần liên thông).
            </Alert>
          )}

          <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_340px]">
            <Panel title="Đồ thị xung đột">
              <div className="grid gap-3">
                <GraphToolbar
                  layout={layout}
                  onLayoutChange={setLayout}
                  groupByComponent={groupByComponent}
                  onToggleGroupByComponent={() => setGroupByComponent(prev => !prev)}
                  componentCount={graph.components.length}
                  hasColoredNodes={hasColoredNodes}
                  showColors={showColors}
                  onToggleShowColors={() => setShowColors(prev => !prev)}
                  onZoomIn={() => canvasRef.current?.zoomIn()}
                  onZoomOut={() => canvasRef.current?.zoomOut()}
                  onFit={() => canvasRef.current?.fit()}
                />

                <GraphCanvas
                  ref={canvasRef}
                  nodes={graph.nodes}
                  edges={graph.edges}
                  components={graph.components}
                  layout={layout}
                  groupByComponent={groupByComponent}
                  showColors={showColors}
                  selected={selection}
                  onSelectNode={handleSelectNode}
                  onSelectEdge={handleSelectEdge}
                  onClearSelection={handleClearSelection}
                />

                <GraphLegend nodes={graph.nodes} showColors={showColors} />

                <p className="text-xs text-ink-subtle">
                  Kéo đỉnh để đổi vị trí · Cuộn chuột để phóng to/thu nhỏ · Bấm đỉnh hoặc cạnh để xem chi tiết
                </p>

                <details className="rounded-lg border border-line bg-surface px-3 py-2 text-[13px]">
                  <summary className="cursor-pointer font-semibold text-ink">
                    Danh sách xung đột dạng văn bản ({graph.edges.length} cạnh)
                  </summary>
                  {graph.edges.length > TEXT_LIST_LIMIT && (
                    <p className="mt-2 text-xs text-ink-subtle">
                      Đang hiển thị {TEXT_LIST_LIMIT} / {graph.edges.length} cạnh đầu tiên.
                    </p>
                  )}
                  <ul className="mt-2 grid max-h-48 gap-1 overflow-y-auto pl-5 text-xs text-ink-muted list-disc">
                    {graph.edges.slice(0, TEXT_LIST_LIMIT).map(edge => (
                      <li key={`${edge.source}-${edge.target}`}>
                        <span className="font-mono font-semibold text-ink">{edge.source}</span> —{' '}
                        <span className="font-mono font-semibold text-ink">{edge.target}</span>:{' '}
                        {edge.weight} sinh viên chung
                      </li>
                    ))}
                  </ul>
                </details>
              </div>
            </Panel>

            <GraphInspector
              nodes={graph.nodes}
              edges={graph.edges}
              components={graph.components}
              showColors={showColors}
              selection={selection}
              onSelectNode={handleSelectNode}
              onClearSelection={handleClearSelection}
              onFocusCluster={handleFocusCluster}
            />
          </div>
        </div>
      )}
    </>
  );
}

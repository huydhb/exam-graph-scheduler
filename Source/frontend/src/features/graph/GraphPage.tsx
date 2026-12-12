import { HelpCircle } from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useActiveDataset } from '../../components/layout/ActiveDatasetContext';
import PageHeader from '../../components/layout/PageHeader';
import Alert from '../../components/ui/Alert';
import { Button, ButtonLink } from '../../components/ui/Button';
import Panel from '../../components/ui/Panel';
import Tabs from '../../components/ui/Tabs';
import { USE_MOCK } from '../../services/apiMode';
import { F04_EXAMPLE_DATASET_ID } from '../simulation/api';
import CurrentStepPanel from '../simulation/CurrentStepPanel';
import PlaybackControls from '../simulation/PlaybackControls';
import StateTable from '../simulation/StateTable';
import { useSimulation } from '../simulation/useSimulation';
import { fetchGraph } from './api';
import GraphCanvas from './GraphCanvas';
import GraphInspector from './GraphInspector';
import GraphLegend from './GraphLegend';
import GraphMetricsBar from './GraphMetricsBar';
import GraphToolbar from './GraphToolbar';
import LowerBoundCard from './LowerBoundCard';
import type {
  ConflictEdge,
  GraphCanvasHandle,
  GraphLayout,
  GraphMetrics,
  GraphResponse,
  GraphSelection,
  SubjectNode,
} from './types';
import { useLowerBound } from './useLowerBound';

type GraphMode = 'explore' | 'simulate';

const GRAPH_TABS = [
  { id: 'explore', label: 'Khám phá đồ thị' },
  { id: 'simulate', label: 'Mô phỏng từng bước' },
];

const TEXT_LIST_LIMIT = 100;
const EMPTY_IDS: string[] = [];
const EMPTY_NODES: SubjectNode[] = [];
const EMPTY_EDGES: ConflictEdge[] = [];

/**
 * Trang Đồ thị & Mô phỏng (/graph): kết hợp khám phá đồ thị xung đột (F02, F03, F06),
 * phát lại thuật toán tô màu từng bước (F07) và chứng minh cận dưới clique (F13) trên cùng một `<GraphCanvas />`.
 */
export default function GraphPage() {
  const { dataset, ready: datasetReady } = useActiveDataset();
  const canvasRef = useRef<GraphCanvasHandle>(null);

  const [graph, setGraph] = useState<GraphResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [reloadTick, setReloadTick] = useState(0);

  const [mode, setMode] = useState<GraphMode>('explore');
  const [useF04Example, setUseF04Example] = useState(false);
  const lastSyncedRunIdRef = useRef<string | null>(null);

  const [layout, setLayout] = useState<GraphLayout>('cose');
  const [groupByComponent, setGroupByComponent] = useState(false);
  const [showColors, setShowColors] = useState(true);
  const [selection, setSelection] = useState<GraphSelection>(null);

  useEffect(() => {
    setUseF04Example(false);
    lastSyncedRunIdRef.current = null;
  }, [dataset.id]);

  useEffect(() => {
    if (!datasetReady) return;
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
  }, [dataset.id, datasetReady, reloadTick]);

  const isSimulating = mode === 'simulate';
  const isF04Active = isSimulating && USE_MOCK && useF04Example;
  const activeDatasetId = isF04Active ? F04_EXAMPLE_DATASET_ID : dataset.id;
  const hasGraphData = Boolean(graph && graph.nodes.length > 0);

  const sim = useSimulation({
    datasetId: activeDatasetId,
    enabled: datasetReady && isSimulating,
  });

  const lowerBound = useLowerBound({
    datasetId: activeDatasetId,
    enabled: datasetReady && hasGraphData,
  });

  useEffect(() => {
    if (mode === 'explore' && sim.run?.run_id && sim.run.run_id !== lastSyncedRunIdRef.current) {
      lastSyncedRunIdRef.current = sim.run.run_id;
      setReloadTick(t => t + 1);
    }
  }, [mode, sim.run?.run_id]);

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

  const handleSelectCliqueSubject = useCallback(
    (subjectId: string) => {
      if (!isSimulating) {
        setSelection({ kind: 'node', id: subjectId });
      }
      canvasRef.current?.focusNodes([subjectId]);
    },
    [isSimulating],
  );

  const f04Summary = useMemo<{ metrics: GraphMetrics; components: string[][] } | null>(() => {
    if (!isF04Active || !sim.run) return null;
    const vertices = sim.run.nodes.length;
    const edges = sim.run.edges.length;
    const density = vertices >= 2 ? Number(((2 * edges) / (vertices * (vertices - 1))).toFixed(4)) : 0;
    const maxDegree = sim.run.nodes.reduce((max, node) => Math.max(max, node.degree), 0);
    const isolated = sim.run.nodes.filter(node => node.degree === 0).map(node => node.id);
    return {
      metrics: { vertices, edges, density, max_degree: maxDegree, isolated },
      components: [sim.run.nodes.map(node => node.id)],
    };
  }, [isF04Active, sim.run]);

  const uncoloredGraphNodes = useMemo(
    () => (graph ? graph.nodes.map(node => ({ ...node, color_id: null })) : EMPTY_NODES),
    [graph],
  );

  const hasColoredNodes = graph?.nodes.some(node => node.color_id !== null) ?? false;
  const displayMetrics = f04Summary?.metrics ?? graph?.metrics;
  const displayComponents = f04Summary?.components ?? graph?.components ?? [];
  const displayNodes = isSimulating
    ? (sim.stepState?.nodes ?? (isF04Active ? EMPTY_NODES : uncoloredGraphNodes))
    : (graph?.nodes ?? EMPTY_NODES);
  const displayEdges = isSimulating
    ? (sim.run?.edges ?? (isF04Active ? EMPTY_EDGES : (graph?.edges ?? EMPTY_EDGES)))
    : (graph?.edges ?? EMPTY_EDGES);
  const activeShowColors = isSimulating ? true : showColors;

  const description = f04Summary
    ? `Ví dụ 4 môn (F04): ${f04Summary.metrics.vertices} môn thi, ${f04Summary.metrics.edges} cạnh xung đột.`
    : graph
      ? `Đồ thị xung đột của ${dataset.name}: ${graph.metrics.vertices} môn thi, ${graph.metrics.edges} cạnh xung đột.`
      : 'Trực quan hóa đồ thị xung đột môn học và các thành phần liên thông.';

  return (
    <>
      <PageHeader
        title="Đồ thị & Mô phỏng"
        description={description}
        actions={
          <div className="flex flex-col items-start gap-2 sm:flex-row sm:items-center">
            {hasGraphData && (
              <Button
                variant={lowerBound.isOpen ? 'primary' : 'secondary'}
                aria-expanded={lowerBound.isOpen}
                aria-controls="lower-bound-panel"
                onClick={lowerBound.toggle}
              >
                <HelpCircle size={16} aria-hidden="true" />
                Vì sao không thể ít ca hơn?
              </Button>
            )}
            <ButtonLink to="/datasets">Đổi bộ dữ liệu</ButtonLink>
          </div>
        }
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

      {graph && graph.nodes.length > 0 && displayMetrics && (
        <div className="grid grid-cols-1 gap-5 min-w-0">
          <GraphMetricsBar
            metrics={displayMetrics}
            componentCount={displayComponents.length}
          />

          <div className="min-w-0">
            <Tabs
              label="Chế độ trang đồ thị"
              tabs={GRAPH_TABS}
              value={mode}
              onChange={nextMode => setMode(nextMode as GraphMode)}
            />

            <div
              id={`panel-${mode}`}
              role="tabpanel"
              aria-labelledby={`tab-${mode}`}
              className="grid grid-cols-1 gap-5 min-w-0"
            >
              {isF04Active && (
                <Alert tone="info">
                  Đang phát lại <strong>Ví dụ 4 môn (F04)</strong> — đối chiếu trực tiếp với bảng chạy tay trong tài liệu thiết kế.
                </Alert>
              )}

              {groupByComponent && (
                <Alert tone="info">
                  Các cụm này không chung sinh viên — có thể thi song song ({displayComponents.length} thành phần liên thông).
                </Alert>
              )}

              {isSimulating && sim.error && (
                <Alert tone="danger">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <span>{sim.error}</span>
                    <Button compact onClick={sim.retry}>
                      Thử lại
                    </Button>
                  </div>
                </Alert>
              )}

              {isSimulating && sim.run && sim.run.nodes.length === 0 && (
                <Alert tone="info">
                  <span>Chưa có dữ liệu môn thi trong lượt chạy mô phỏng.</span>
                </Alert>
              )}

              {lowerBound.isOpen && (
                <LowerBoundCard
                  data={lowerBound.data}
                  nodes={displayNodes}
                  edges={displayEdges}
                  loading={lowerBound.loading}
                  error={lowerBound.error}
                  onRetry={lowerBound.retry}
                  onFocusClique={handleFocusCluster}
                  onSelectSubject={handleSelectCliqueSubject}
                  onClose={lowerBound.close}
                />
              )}

              <div className="grid grid-cols-1 items-start gap-5 xl:grid-cols-[minmax(0,1fr)_316px]">
                <Panel
                  className="min-w-0"
                  title={isSimulating ? 'Đồ thị mô phỏng từng bước' : 'Đồ thị xung đột'}
                >
                  <div className="grid grid-cols-1 gap-3 min-w-0">
                    <GraphToolbar
                      layout={layout}
                      onLayoutChange={setLayout}
                      groupByComponent={groupByComponent}
                      onToggleGroupByComponent={() => setGroupByComponent(prev => !prev)}
                      componentCount={displayComponents.length}
                      hasColoredNodes={!isSimulating && hasColoredNodes}
                      showColors={activeShowColors}
                      onToggleShowColors={() => setShowColors(prev => !prev)}
                      onZoomIn={() => canvasRef.current?.zoomIn()}
                      onZoomOut={() => canvasRef.current?.zoomOut()}
                      onFit={() => canvasRef.current?.fit()}
                    />

                    <GraphCanvas
                      ref={canvasRef}
                      nodes={displayNodes}
                      edges={displayEdges}
                      components={displayComponents}
                      layout={layout}
                      groupByComponent={groupByComponent}
                      showColors={activeShowColors}
                      selected={isSimulating ? null : selection}
                      activeNode={isSimulating ? (sim.stepState?.activeNode ?? null) : null}
                      highlightedEdges={
                        isSimulating ? (sim.stepState?.highlightedEdges ?? EMPTY_IDS) : EMPTY_IDS
                      }
                      cliqueNodes={lowerBound.activeClique}
                      onSelectNode={isSimulating ? undefined : handleSelectNode}
                      onSelectEdge={isSimulating ? undefined : handleSelectEdge}
                      onClearSelection={isSimulating ? undefined : handleClearSelection}
                    />

                    {isSimulating && (
                      <PlaybackControls
                        algorithm={sim.algorithm}
                        onAlgorithmChange={sim.setAlgorithm}
                        stepIndex={sim.stepIndex}
                        totalSteps={sim.totalSteps}
                        isPlaying={sim.isPlaying}
                        speed={sim.speed}
                        onSpeedChange={sim.setSpeed}
                        onPlayToggle={sim.togglePlay}
                        onPrev={sim.prev}
                        onNext={sim.next}
                        onReset={sim.reset}
                        onSeek={sim.seek}
                        disabled={sim.loading || !sim.run}
                        showF04Toggle={USE_MOCK}
                        useF04Example={useF04Example}
                        onToggleF04Example={() => setUseF04Example(prev => !prev)}
                      />
                    )}

                    <GraphLegend
                      nodes={displayNodes}
                      showColors={activeShowColors}
                      cliqueSize={lowerBound.activeClique.length}
                    />

                    {!isSimulating && (
                      <>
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
                          <ul className="mt-2 grid max-h-48 list-disc gap-1 overflow-y-auto pl-5 text-xs text-ink-muted">
                            {graph.edges.slice(0, TEXT_LIST_LIMIT).map(edge => (
                              <li key={`${edge.source}-${edge.target}`}>
                                <span className="font-mono font-semibold text-ink">{edge.source}</span> —{' '}
                                <span className="font-mono font-semibold text-ink">{edge.target}</span>:{' '}
                                {edge.weight} sinh viên chung
                              </li>
                            ))}
                          </ul>
                        </details>
                      </>
                    )}
                  </div>
                </Panel>

                {isSimulating ? (
                  <CurrentStepPanel
                    algorithm={sim.algorithm}
                    run={sim.run}
                    stepState={sim.stepState}
                    loading={sim.loading}
                  />
                ) : (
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
                )}
              </div>

              {isSimulating && sim.stepState && sim.stepState.nodes.length > 0 && (
                <StateTable algorithm={sim.algorithm} stepState={sim.stepState} />
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}

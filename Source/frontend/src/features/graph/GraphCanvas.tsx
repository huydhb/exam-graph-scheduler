import cytoscape from 'cytoscape';
import {
  forwardRef,
  useEffect,
  useImperativeHandle,
  useMemo,
  useRef,
  useState,
} from 'react';
import { slotColor } from '../../components/ui/slotColors';
import {
  LARGE_GRAPH_THRESHOLD,
  buildLayoutOptions,
  canonicalEdgeId,
  computeGridEdgeCurveOffsets,
  toCytoscapeElements,
} from './graphHelpers';
import { buildGraphStyle } from './graphStyle';
import type {
  ConflictEdge,
  GraphCanvasHandle,
  GraphLayout,
  GraphSelection,
  SubjectNode,
} from './types';
import { useReducedMotion } from './useReducedMotion';

export interface GraphCanvasProps {
  nodes: readonly SubjectNode[];
  edges: readonly ConflictEdge[];
  components?: readonly string[][];
  layout?: GraphLayout;
  groupByComponent?: boolean;
  showColors?: boolean;
  selected?: GraphSelection;
  activeNode?: string | null;
  highlightedEdges?: readonly string[];
  conflictEdges?: readonly string[];
  cliqueNodes?: readonly string[];
  onSelectNode?: (nodeId: string) => void;
  onSelectEdge?: (edge: { id: string; source: string; target: string; weight: number }) => void;
  onClearSelection?: () => void;
  ariaLabel?: string;
  className?: string;
}

const MIN_ZOOM = 0.1;
const MAX_ZOOM = 3;
const EMPTY_IDS: readonly string[] = [];
const EMPTY_COMPONENTS: readonly string[][] = [];

interface TooltipState {
  id: string;
  name: string;
  slotText: string;
  colorId: number | null;
  x: number;
  y: number;
}

const GraphCanvas = forwardRef<GraphCanvasHandle, GraphCanvasProps>(function GraphCanvas(
  {
    nodes,
    edges,
    components = EMPTY_COMPONENTS,
    layout = 'cose',
    groupByComponent = false,
    showColors = true,
    selected = null,
    activeNode = null,
    highlightedEdges = EMPTY_IDS,
    conflictEdges = EMPTY_IDS,
    cliqueNodes = EMPTY_IDS,
    onSelectNode,
    onSelectEdge,
    onClearSelection,
    ariaLabel,
    className = 'h-[480px] w-full',
  },
  ref,
) {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);
  const reducedMotion = useReducedMotion();
  const [imperativeConflicts, setImperativeConflicts] = useState<string[]>([]);
  const [tooltip, setTooltip] = useState<TooltipState | null>(null);

  const callbacksRef = useRef({ onSelectNode, onSelectEdge, onClearSelection });
  callbacksRef.current = { onSelectNode, onSelectEdge, onClearSelection };

  const mergedConflicts = useMemo(
    () => (imperativeConflicts.length > 0 ? [...conflictEdges, ...imperativeConflicts] : conflictEdges),
    [conflictEdges, imperativeConflicts],
  );

  // Khóa cấu trúc đồ thị: chỉ chạy lại layout khi tập đỉnh, cạnh hoặc chế độ cụm thay đổi.
  const structureKey = useMemo(() => {
    const nodeKey = nodes.map(n => n.id).join(',');
    const edgeKey = edges.map(e => canonicalEdgeId(e.source, e.target)).join(',');
    const compKey = groupByComponent ? components.map(c => c.join(',')).join('|') : '';
    return `${nodeKey}::${edgeKey}::${groupByComponent ? '1' : '0'}::${compKey}`;
  }, [nodes, edges, components, groupByComponent]);

  const appliedStructureRef = useRef<string>('');
  const appliedLayoutRef = useRef<GraphLayout | null>(null);
  const activeLayoutRef = useRef<cytoscape.Layouts | null>(null);
  const gridCurveOffsetsRef = useRef<Map<string, number>>(new Map());

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const cy = cytoscape({
      container,
      elements: [],
      style: [],
      minZoom: MIN_ZOOM,
      maxZoom: MAX_ZOOM,
      boxSelectionEnabled: false,
    });
    cyRef.current = cy;

    cy.on('tap', 'node.subject', event => {
      callbacksRef.current.onSelectNode?.(event.target.id());
    });
    cy.on('tap', 'edge', event => {
      const data = event.target.data() as { id: string; source: string; target: string; weight: number };
      callbacksRef.current.onSelectEdge?.(data);
    });
    cy.on('tap', event => {
      if (event.target === cy || event.target.hasClass('cluster')) {
        callbacksRef.current.onClearSelection?.();
      }
    });
    cy.on('mouseover', 'node.subject', event => {
      const data = event.target.data() as { id: string; name: string; slotText: string; colorId: number | null };
      const pos = event.renderedPosition;
      const box = container.getBoundingClientRect();
      setTooltip({
        id: data.id,
        name: data.name,
        slotText: data.slotText,
        colorId: data.colorId,
        x: Math.min(Math.max(12, pos.x + 14), Math.max(12, box.width - 190)),
        y: Math.min(Math.max(12, pos.y - 12), Math.max(12, box.height - 64)),
      });
    });
    cy.on('mouseout drag', 'node.subject', () => setTooltip(null));
    cy.on('pan zoom', () => setTooltip(null));

    let prevWidth = container.clientWidth;
    let resizeRafId = 0;
    let pendingFit = false;
    const observer = new ResizeObserver(() => {
      const nextWidth = container.clientWidth;
      if (nextWidth > 0 && nextWidth !== prevWidth) {
        pendingFit = true;
      }
      prevWidth = nextWidth;
      window.cancelAnimationFrame(resizeRafId);
      resizeRafId = window.requestAnimationFrame(() => {
        if (cy.destroyed()) return;
        const shouldFit = pendingFit;
        pendingFit = false;
        cy.resize();
        if (shouldFit && cy.elements().length > 0) {
          cy.stop(true, false);
          cy.fit(undefined, 36);
        }
        cy.forceRender();
      });
    });
    observer.observe(container);

    return () => {
      window.cancelAnimationFrame(resizeRafId);
      activeLayoutRef.current?.stop();
      cy.stop(true, false);
      observer.disconnect();
      cy.destroy();
      cyRef.current = null;
      appliedStructureRef.current = '';
      appliedLayoutRef.current = null;
      gridCurveOffsetsRef.current = new Map();
    };
  }, []);

  useEffect(() => {
    const cy = cyRef.current;
    if (!cy) return;
    cy.style(buildGraphStyle(nodes.length, groupByComponent, layout));
  }, [nodes.length, groupByComponent, layout]);

  useEffect(() => {
    const cy = cyRef.current;
    if (!cy) return;

    const elements = toCytoscapeElements({
      nodes,
      edges,
      components,
      groupByComponent,
      showColors,
      selectedNodeId: selected?.kind === 'node' ? selected.id : null,
      activeNode,
      highlightedEdges,
      conflictEdges: mergedConflicts,
      cliqueNodes,
    });

    const structureChanged = appliedStructureRef.current !== structureKey;
    const layoutChanged = appliedLayoutRef.current !== layout;

    const applyGridCurves = () => {
      if (layout === 'grid' && nodes.length <= LARGE_GRAPH_THRESHOLD) {
        const positionedNodes = cy.nodes('node.subject').map(node => ({
          id: node.id(),
          x: node.position('x'),
          y: node.position('y'),
          radius: node.outerWidth() / 2,
        }));
        const edgeList = cy.edges().map(edge => ({
          id: edge.id(),
          source: edge.source().id(),
          target: edge.target().id(),
        }));
        const offsets = computeGridEdgeCurveOffsets(positionedNodes, edgeList);
        gridCurveOffsetsRef.current = offsets;
        cy.batch(() => {
          cy.edges().forEach(edge => {
            const offset = offsets.get(edge.id());
            if (offset !== undefined) {
              edge.data('curveOffset', offset);
              edge.addClass('grid-curved');
            } else {
              edge.removeClass('grid-curved');
            }
          });
        });
      } else {
        gridCurveOffsetsRef.current = new Map();
        cy.edges().removeClass('grid-curved');
      }
    };

    const runLayout = () => {
      activeLayoutRef.current?.stop();
      cy.stop(true, false);
      gridCurveOffsetsRef.current = new Map();
      cy.edges().removeClass('grid-curved');
      const instance = cy.layout(
        buildLayoutOptions(layout, { animate: !reducedMotion, nodeCount: nodes.length }),
      );
      activeLayoutRef.current = instance;
      instance.one('layoutstop', () => {
        if (cy.destroyed()) return;
        applyGridCurves();
        cy.fit(undefined, 36);
      });
      instance.run();
    };

    if (structureChanged) {
      setTooltip(null);
      activeLayoutRef.current?.stop();
      cy.stop(true, false);
      cy.batch(() => {
        cy.elements().remove();
        if (elements.length > 0) cy.add(elements);
        if (selected) cy.$id(selected.id).select();
      });
      appliedStructureRef.current = structureKey;
      appliedLayoutRef.current = layout;
      if (nodes.length > 0) runLayout();
    } else {
      cy.batch(() => {
        cy.elements(':selected').unselect();
        for (const ele of elements) {
          const id = ele.data.id;
          if (!id) continue;
          const target = cy.$id(id);
          if (target.length === 0) continue;
          target.data(ele.data);
          target.classes(typeof ele.classes === 'string' ? ele.classes : '');
          const curveOffset =
            layout === 'grid' && !layoutChanged ? gridCurveOffsetsRef.current.get(id) : undefined;
          if (curveOffset !== undefined) {
            target.data('curveOffset', curveOffset);
            target.addClass('grid-curved');
          }
        }
        if (selected) cy.$id(selected.id).select();
      });
      if (layoutChanged && nodes.length > 0) {
        appliedLayoutRef.current = layout;
        runLayout();
      }
    }
  }, [
    nodes,
    edges,
    components,
    layout,
    groupByComponent,
    showColors,
    selected,
    activeNode,
    highlightedEdges,
    mergedConflicts,
    cliqueNodes,
    structureKey,
    reducedMotion,
  ]);

  useImperativeHandle(ref, () => {
    const stepZoom = (factor: number) => {
      const cy = cyRef.current;
      if (!cy) return;
      cy.stop(true, false);
      cy.resize();
      const next = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, cy.zoom() * factor));
      const renderedPosition = { x: cy.width() / 2, y: cy.height() / 2 };
      if (reducedMotion) {
        cy.zoom({ level: next, renderedPosition });
      } else {
        cy.animate({ zoom: { level: next, renderedPosition } }, { duration: 180 });
      }
    };

    return {
      fit: () => {
        const cy = cyRef.current;
        if (!cy) return;
        cy.stop(true, false);
        cy.resize();
        if (reducedMotion || nodes.length > 100) {
          cy.fit(undefined, 36);
        } else {
          cy.animate({ fit: { eles: cy.elements(), padding: 36 } }, { duration: 220 });
        }
      },
      zoomIn: () => stepZoom(1.25),
      zoomOut: () => stepZoom(0.8),
      focusNodes: (nodeIds: string[]) => {
        const cy = cyRef.current;
        if (!cy || nodeIds.length === 0) return;
        const idSet = new Set(nodeIds);
        const collection = cy.nodes().filter(node => idSet.has(node.id()));
        if (collection.length === 0) return;
        cy.stop(true, false);
        cy.resize();
        if (reducedMotion || nodes.length > 100) {
          cy.fit(collection, 64);
        } else {
          cy.animate({ fit: { eles: collection, padding: 64 } }, { duration: 260 });
        }
      },
      highlightConflict: (edgeIds: string[]) => setImperativeConflicts(edgeIds),
    };
  }, [reducedMotion, nodes.length]);

  return (
    <div className="relative overflow-hidden rounded-lg border border-line bg-surface">
      <div
        ref={containerRef}
        role="img"
        aria-label={ariaLabel ?? `Đồ thị xung đột gồm ${nodes.length} môn học và ${edges.length} cạnh.`}
        className={className}
        style={{
          backgroundImage: 'radial-gradient(#cbd5e1 1px, transparent 1px)',
          backgroundSize: '20px 20px',
        }}
      />
      {tooltip && (
        <div
          aria-hidden="true"
          className="pointer-events-none absolute z-30 max-w-[200px] rounded-lg border border-line bg-white/95 px-2.5 py-1.5 text-xs shadow-sm"
          style={{ left: tooltip.x, top: tooltip.y }}
        >
          <div className="font-mono font-bold text-ink">{tooltip.id}</div>
          <div className="truncate text-ink-muted">{tooltip.name}</div>
          <div className="mt-1 flex items-center gap-1.5 font-semibold text-ink">
            <span
              className="size-2.5 shrink-0 rounded-full border border-black/10"
              style={{ backgroundColor: tooltip.colorId === null ? '#cbd5e1' : slotColor(tooltip.colorId) }}
            />
            <span>{tooltip.slotText}</span>
          </div>
        </div>
      )}
    </div>
  );
});

export default GraphCanvas;

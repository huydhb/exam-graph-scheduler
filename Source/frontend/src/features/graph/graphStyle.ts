import type cytoscape from 'cytoscape';
import type { GraphLayout } from './types';

type ExtendedNodeStyle = cytoscape.Css.Node & {
  'underlay-shape'?: 'ellipse' | 'round-rectangle';
  'overlay-shape'?: 'ellipse' | 'round-rectangle';
  'underlay-color'?: string;
  'underlay-padding'?: number;
  'underlay-opacity'?: number;
};

/** Stylesheet Cytoscape theo quy ước F06, F03 (cụm), F07 (đỉnh đang xét), F09/F12 (vi phạm) và F13 (clique). */
export function buildGraphStyle(
  nodeCount: number,
  groupByComponent: boolean,
  layout: GraphLayout = 'cose',
): cytoscape.StylesheetStyle[] {
  const isLarge = nodeCount > 100;
  const isGridSmall = layout === 'grid' && !isLarge;
  // Đường cong `haystack` không hỗ trợ compound parent node nên chuyển sang `straight` khi bật Xem theo cụm.
  const edgeCurveStyle = isLarge ? (groupByComponent ? 'straight' : 'haystack') : 'bezier';

  return [
    {
      selector: 'node.subject',
      style: {
        label: 'data(label)',
        width: 'data(size)',
        height: 'data(size)',
        'background-color': 'data(bgColor)',
        color: 'data(textColor)',
        'border-width': 2,
        'border-color': 'data(borderColor)',
        'font-family': '"Inter Variable", "Inter", "Segoe UI", system-ui, sans-serif',
        'font-size': isLarge ? 10 : 12,
        'font-weight': 700,
        'text-valign': 'center',
        'text-halign': 'center',
        'underlay-shape': 'ellipse',
        'overlay-shape': 'ellipse',
        ...(isLarge ? { 'min-zoomed-font-size': 9 } : {}),
      } as ExtendedNodeStyle,
    },
    {
      selector: 'node.cluster',
      style: {
        label: 'data(label)',
        shape: 'roundrectangle',
        padding: isGridSmall ? '64px' : '18px',
        'background-color': '#f8fafc',
        'background-opacity': 0.72,
        'border-width': 1.5,
        'border-style': 'dashed',
        'border-color': '#94a3b8',
        color: '#44536b',
        'font-size': 12,
        'font-weight': 600,
        'text-valign': 'top',
        'text-halign': 'center',
        'text-margin-y': isGridSmall ? -10 : -6,
        'z-index': 1,
      },
    },
    {
      selector: 'edge',
      style: {
        width: 'data(width)',
        'line-color': '#cbd5e1',
        'curve-style': edgeCurveStyle,
        ...(isLarge
          ? { label: '' }
          : {
              label: 'data(weight)',
              'font-size': 10,
              color: '#65758c',
              'text-background-color': '#ffffff',
              'text-background-opacity': 0.94,
              'text-background-shape': 'roundrectangle',
              'text-background-padding': '2px',
              ...(nodeCount > 20 ? { 'min-zoomed-font-size': 8 } : {}),
            }),
      },
    },
    ...(isLarge
      ? []
      : [
          {
            selector: 'edge.grid-curved',
            style: {
              'curve-style': 'unbundled-bezier' as const,
              'control-point-distances': 'data(curveOffset)',
              'control-point-weights': 0.5,
              'edge-distances': 'node-position' as const,
            },
          },
        ]),
    {
      selector: 'node.dimmed',
      style: { opacity: 0.28 },
    },
    {
      selector: 'edge.dimmed',
      style: { opacity: 0.18 },
    },
    {
      selector: 'node.subject:selected',
      style: {
        'border-color': '#174bb8',
        'border-width': 4,
        'underlay-color': '#2563eb',
        'underlay-padding': 4,
        'underlay-opacity': 0.22,
        'z-index': 10,
      },
    },
    {
      selector: 'edge.highlighted, edge:selected',
      style: {
        'line-color': '#2563eb',
        width: 3,
        opacity: 1,
        'z-index': 10,
      },
    },
    {
      selector: 'node.clique',
      style: {
        'border-color': '#152238',
        'border-width': 5,
        'underlay-color': '#2563eb',
        'underlay-padding': 6,
        'underlay-opacity': 0.26,
        'min-zoomed-font-size': 0,
        opacity: 1,
        'z-index': 15,
      } as ExtendedNodeStyle,
    },
    {
      selector: 'node.clique:selected',
      style: {
        'border-color': '#174bb8',
        'border-width': 5,
        'underlay-color': '#2563eb',
        'underlay-padding': 7,
        'underlay-opacity': 0.36,
        'z-index': 16,
      } as ExtendedNodeStyle,
    },
    {
      selector: 'edge.clique',
      style: {
        'line-color': '#152238',
        width: 3.5,
        opacity: 1,
        'z-index': 14,
        ...(isLarge
          ? {}
          : {
              color: '#152238',
              'font-weight': 700,
              'min-zoomed-font-size': 0,
            }),
      },
    },
    {
      selector: 'node.active',
      style: {
        width: 'data(activeSize)',
        height: 'data(activeSize)',
        'border-color': '#eab308',
        'border-width': 4,
        'z-index': 20,
      },
    },
    {
      selector: 'edge.conflict',
      style: {
        'line-color': '#dc2626',
        'line-style': 'dashed',
        'line-dash-pattern': [6, 4],
        width: 3,
        opacity: 1,
        'z-index': 25,
      },
    },
  ];
}

import cytoscape from 'cytoscape';
import { useEffect, useRef } from 'react';
import { slotColor } from '../../components/ui/slotColors';
import type { Overview } from './types';

const UNCOLORED = '#cbd5e1';

/** Đồ thị xung đột thu nhỏ, chỉ để xem: đỉnh tô theo ca, không kéo hay phóng to. Bản tương tác nằm ở trang Đồ thị. */
export default function MiniGraph({ nodes, edges }: { nodes: Overview['nodes']; edges: Overview['edge_list'] }) {
  const container = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!container.current) return;
    const radius = 140;
    const graph = cytoscape({
      container: container.current,
      elements: [
        // Đặt sẵn các đỉnh trên một vòng tròn để bố cục ổn định giữa các lần vẽ.
        ...nodes.map((node, index) => ({
          data: { id: node.id, color: node.color_id === null ? UNCOLORED : slotColor(node.color_id) },
          position: { x: radius * Math.cos((2 * Math.PI * index) / nodes.length), y: radius * Math.sin((2 * Math.PI * index) / nodes.length) },
        })),
        ...edges.map((edge, index) => ({ data: { id: `e${index}`, source: edge.source, target: edge.target } })),
      ],
      style: [
        { selector: 'node', style: { label: 'data(id)', 'background-color': 'data(color)', color: '#ffffff', 'font-size': 9, 'font-weight': 700, 'text-valign': 'center', 'text-halign': 'center', width: 26, height: 26 } },
        { selector: 'edge', style: { width: 1, 'line-color': '#93a8c9', 'curve-style': 'straight' } },
      ],
      layout: { name: 'cose', animate: false, randomize: false, fit: true, padding: 24, nodeRepulsion: () => 9000 },
      userZoomingEnabled: false, userPanningEnabled: false, boxSelectionEnabled: false, autoungrabify: true,
    });
    return () => graph.destroy();
  }, [nodes, edges]);

  return <div ref={container} role="img" className="h-72 w-full rounded-lg border border-line bg-surface"
    aria-label={`Đồ thị xung đột gồm ${nodes.length} môn và ${edges.length} cạnh, đỉnh được tô theo ca.`} />;
}

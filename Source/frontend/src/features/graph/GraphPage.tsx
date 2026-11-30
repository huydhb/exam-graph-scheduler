import { useEffect, useRef, useState } from 'react';
import cytoscape from 'cytoscape';
import { courses, edges } from '../../mocks/dataset';

export default function GraphPage() {
  const container = useRef<HTMLDivElement>(null);
  const graph = useRef<cytoscape.Core | null>(null);
  const [selection, setSelection] = useState('Chọn một đỉnh hoặc cạnh để xem chi tiết.');

  useEffect(() => {
    if (!container.current) return;
    const instance = cytoscape({ container: container.current,
      elements: [
        ...courses.map(course => ({ data: { id: course.id, label: course.id } })),
        ...edges.map((edge, index) => ({ data: { id: `e${index}`, ...edge } })),
      ],
      style: [
        { selector: 'node', style: { label: 'data(label)', 'background-color': '#e2e8f0', color: '#1e293b', 'text-valign': 'center', 'text-halign': 'center', width: 56, height: 56, 'border-width': 2, 'border-color': '#94a3b8', 'font-size': 13 } },
        { selector: 'edge', style: { width: 2, 'line-color': '#cbd5e1', 'curve-style': 'bezier' } },
        { selector: ':selected', style: { 'border-color': '#2563eb', 'line-color': '#2563eb', 'border-width': 4 } },
      ],
      layout: { name: 'circle', padding: 45, animate: false }, minZoom: 0.4, maxZoom: 3,
    });
    graph.current = instance;
    instance.on('tap', 'node', event => {
      const course = courses.find(item => item.id === event.target.id());
      if (course) setSelection(`${course.id} — ${course.name}: ${course.studentCount} sinh viên.`);
    });
    instance.on('tap', 'edge', event => {
      const data = event.target.data() as { source: string; target: string; sharedStudents: number };
      setSelection(`${data.source} và ${data.target}: ${data.sharedStudents} sinh viên chung.`);
    });
    const observer = new ResizeObserver(() => { instance.resize(); instance.fit(undefined, 45); });
    observer.observe(container.current);
    return () => { observer.disconnect(); instance.destroy(); graph.current = null; };
  }, []);

  return <div className="graph-layout"><section className="panel graph-panel">
    <div className="panel-heading"><div><h2>Đồ thị xung đột</h2><p>6 đỉnh · 8 cạnh · Chưa tô màu</p></div>
      <button onClick={() => graph.current?.fit(undefined, 45)}>Vừa khung</button></div>
    <div ref={container} className="graph-canvas" role="img" aria-label="Đồ thị mẫu 6 môn học, 8 cạnh. Danh sách xung đột tương đương nằm bên dưới." />
    <p className="graph-hint">Kéo đỉnh để đổi vị trí · Cuộn để phóng to</p>
    <details><summary>Danh sách xung đột dạng văn bản</summary><ul>{edges.map(edge =>
      <li key={`${edge.source}-${edge.target}`}>{edge.source} — {edge.target}: {edge.sharedStudents} sinh viên chung</li>)}</ul></details>
  </section><aside className="panel"><span className="eyebrow">CHI TIẾT ĐỒ THỊ</span><h2>Khám phá mô hình</h2>
    <p role="status">{selection}</p><hr /><h3>Quy ước</h3><p>Mỗi đỉnh là một môn học. Mỗi cạnh thể hiện hai môn có sinh viên chung.</p>
    <div className="notice">Các đỉnh đang chưa tô màu. Trình mô phỏng Welsh–Powell / DSATUR sẽ được ghép với log từ backend.</div>
  </aside></div>;
}

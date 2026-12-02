import { useState } from 'react';
import Panel from '../../components/ui/Panel';
import StatusBadge from '../../components/ui/StatusBadge';
import SubjectMenu from './SubjectMenu';
import type { Practice } from './usePractice';

/** Danh sách "Môn chưa xếp"; thả một môn vào đây để bỏ xếp. */
export default function UnassignedList({ practice }: { practice: Practice }) {
  const { unassigned, graph, k } = practice;
  const [over, setOver] = useState(false);
  return <Panel title="Môn chưa xếp" actions={<StatusBadge tone="info">{unassigned.length} môn</StatusBadge>}>
    <div onDragOver={event => { event.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)}
      onDrop={event => { event.preventDefault(); setOver(false); const id = event.dataTransfer.getData('text/plain'); if (id) practice.place(id, null); }}
      className={`min-h-24 rounded-lg transition-colors ${over ? 'bg-primary-soft' : ''}`}>
      {unassigned.length === 0
        ? <p role="status" className="rounded-lg bg-success-soft px-4 py-3 text-[13px] text-success">Đã xếp đủ {graph?.nodes.length ?? 0} môn.</p>
        : <ul>
          {unassigned.map(node => <li key={node.id} draggable onDragStart={event => { event.dataTransfer.setData('text/plain', node.id); event.dataTransfer.effectAllowed = 'move'; }}
            className="flex cursor-grab items-center justify-between gap-2 border-b border-line py-2 last:border-b-0 active:cursor-grabbing">
            <span className="text-sm font-semibold text-ink">{node.id} · {node.name}</span>
            <SubjectMenu subjectId={node.id} currentColor={undefined} k={k} onPlace={color => practice.place(node.id, color)} />
          </li>)}
        </ul>}
    </div>
  </Panel>;
}

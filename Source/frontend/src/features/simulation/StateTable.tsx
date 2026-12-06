import { useEffect, useRef } from 'react';
import Panel from '../../components/ui/Panel';
import { slotColor, slotLabel } from '../../components/ui/slotColors';
import StatusBadge from '../../components/ui/StatusBadge';
import { useReducedMotion } from '../graph/useReducedMotion';
import type { SimulationAlgorithm, SimulationStepState } from './types';

export interface StateTableProps {
  algorithm: SimulationAlgorithm;
  stepState: SimulationStepState;
}

/**
 * Bảng trạng thái từng môn (F07): mỗi cột một môn, 3 hàng Bậc / d_sat (hoặc Thứ tự theo bậc) / Màu.
 * Hàng d_sat đọc trực tiếp từ `currentStep.dsat_snapshot`, không tính lại ở trình duyệt.
 */
export default function StateTable({ algorithm, stepState }: StateTableProps) {
  const reducedMotion = useReducedMotion();
  const scrollContainerRef = useRef<HTMLDivElement | null>(null);
  const activeHeaderRef = useRef<HTMLTableCellElement | null>(null);
  const { nodes, activeNode, currentStep, degreeOrderRank, coloredCount, totalSteps } = stepState;

  useEffect(() => {
    const container = scrollContainerRef.current;
    const header = activeHeaderRef.current;
    if (!activeNode || !container || !header) return;

    const containerRect = container.getBoundingClientRect();
    const headerRect = header.getBoundingClientRect();
    const stickyCol = container.querySelector('thead th');
    const stickyWidth = stickyCol ? stickyCol.getBoundingClientRect().width : 0;
    const visibleCenterX = containerRect.left + stickyWidth + (containerRect.width - stickyWidth) / 2;
    const headerCenterX = headerRect.left + headerRect.width / 2;
    const maxScrollLeft = Math.max(0, container.scrollWidth - container.clientWidth);
    const nextLeft = Math.min(Math.max(0, container.scrollLeft + (headerCenterX - visibleCenterX)), maxScrollLeft);

    if (typeof container.scrollTo === 'function') {
      container.scrollTo({
        left: nextLeft,
        behavior: reducedMotion ? 'auto' : 'smooth',
      });
    } else {
      container.scrollLeft = nextLeft;
    }
  }, [activeNode, stepState.stepIndex, reducedMotion]);

  const metricRowLabel = algorithm === 'dsatur' ? 'd_sat' : 'Thứ tự theo bậc';

  return (
    <Panel
      className="min-w-0"
      title="Bảng trạng thái từng môn"
      actions={
        <span className="text-xs font-medium text-ink-muted">
          Đã tô {coloredCount} / {totalSteps} môn
        </span>
      }
    >
      <div ref={scrollContainerRef} className="overflow-x-auto rounded-lg border border-line">
        <table className="w-full border-collapse text-center text-[13px]">
          <thead>
            <tr className="border-b border-line bg-surface">
              <th
                scope="col"
                className="sticky left-0 z-10 min-w-[144px] border-r border-line bg-surface px-3 py-2 text-left text-xs font-semibold uppercase tracking-wide text-ink-muted"
              >
                Chỉ số \ Môn
              </th>
              {nodes.map(node => {
                const isActive = node.id === activeNode;
                return (
                  <th
                    key={node.id}
                    ref={isActive ? activeHeaderRef : null}
                    scope="col"
                    title={node.name}
                    aria-current={isActive ? 'step' : undefined}
                    data-active={isActive ? 'true' : undefined}
                    className={`min-w-[78px] border-r border-line px-2.5 py-2 font-mono text-xs font-bold last:border-r-0 ${
                      isActive ? 'bg-warning-soft text-ink ring-2 ring-inset ring-amber-400' : 'text-ink'
                    }`}
                  >
                    {node.id}
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            <tr className="border-b border-line bg-white">
              <th
                scope="row"
                className="sticky left-0 z-10 border-r border-line bg-surface px-3 py-2 text-left text-xs font-semibold text-ink"
              >
                Bậc
              </th>
              {nodes.map(node => {
                const isActive = node.id === activeNode;
                return (
                  <td
                    key={node.id}
                    className={`border-r border-line px-2.5 py-2 font-mono tabular-nums last:border-r-0 ${
                      isActive ? 'bg-warning-soft/70 font-semibold text-ink' : 'text-ink-muted'
                    }`}
                  >
                    {node.degree}
                  </td>
                );
              })}
            </tr>

            <tr className="border-b border-line bg-white">
              <th
                scope="row"
                className="sticky left-0 z-10 border-r border-line bg-surface px-3 py-2 text-left text-xs font-semibold text-ink"
              >
                {metricRowLabel}
              </th>
              {nodes.map(node => {
                const isActive = node.id === activeNode;
                const isFixedActive = Boolean(currentStep?.is_fixed && currentStep.active_node === node.id);

                let content: React.ReactNode = '–';
                if (isFixedActive) {
                  content = <StatusBadge tone="warning">Khóa cố định</StatusBadge>;
                } else if (algorithm === 'dsatur') {
                  const snapshotVal = currentStep?.dsat_snapshot?.[node.id];
                  content = snapshotVal !== undefined ? snapshotVal : '–';
                } else {
                  content = degreeOrderRank[node.id] ?? '–';
                }

                return (
                  <td
                    key={node.id}
                    className={`border-r border-line px-2.5 py-2 font-mono tabular-nums last:border-r-0 ${
                      isActive ? 'bg-warning-soft/70 font-semibold text-ink' : 'text-ink'
                    }`}
                  >
                    {content}
                  </td>
                );
              })}
            </tr>

            <tr className="bg-white">
              <th
                scope="row"
                className="sticky left-0 z-10 border-r border-line bg-surface px-3 py-2 text-left text-xs font-semibold text-ink"
              >
                Màu
              </th>
              {nodes.map(node => {
                const isActive = node.id === activeNode;
                return (
                  <td
                    key={node.id}
                    className={`border-r border-line px-2.5 py-2 last:border-r-0 ${
                      isActive ? 'bg-warning-soft/70' : ''
                    }`}
                  >
                    {node.color_id === null ? (
                      <span className="text-ink-subtle">–</span>
                    ) : (
                      <span
                        className="inline-flex items-center whitespace-nowrap rounded-md px-2 py-0.5 text-[11px] font-semibold text-white"
                        style={{ backgroundColor: slotColor(node.color_id) }}
                      >
                        {slotLabel(node.color_id)}
                      </span>
                    )}
                  </td>
                );
              })}
            </tr>
          </tbody>
        </table>
      </div>
    </Panel>
  );
}

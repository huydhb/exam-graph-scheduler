import type { GraphMetrics } from './types';

interface GraphMetricsBarProps {
  metrics: GraphMetrics;
  componentCount: number;
}

/** Dải chỉ số mô hình đồ thị F02 & F03: số đỉnh, số cạnh, mật độ, bậc lớn nhất và số cụm liên thông. */
export default function GraphMetricsBar({ metrics, componentCount }: GraphMetricsBarProps) {
  const densityText = `${(metrics.density * 100).toLocaleString('vi-VN', { maximumFractionDigits: 1 })}%`;
  const cards = [
    { label: 'Môn thi (đỉnh)', value: metrics.vertices.toLocaleString('vi-VN') },
    { label: 'Cạnh xung đột', value: metrics.edges.toLocaleString('vi-VN') },
    { label: 'Mật độ đồ thị', value: densityText },
    {
      label: 'Bậc lớn nhất',
      value: String(metrics.max_degree),
      note: metrics.isolated.length > 0 ? `${metrics.isolated.length} đỉnh cô lập` : undefined,
    },
    { label: 'Thành phần liên thông', value: `${componentCount} cụm` },
  ];

  return (
    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
      {cards.map(card => (
        <div key={card.label} className="rounded-panel border border-line bg-white px-4 py-3">
          <strong className="block text-xl font-bold leading-tight text-ink">{card.value}</strong>
          <span className="text-xs text-ink-subtle">{card.label}</span>
          {card.note && <span className="mt-0.5 block text-[11px] text-ink-muted">{card.note}</span>}
        </div>
      ))}
    </div>
  );
}

import { Bar, BarChart, CartesianGrid, LabelList, ResponsiveContainer, XAxis, YAxis } from 'recharts';

export interface ChartBar { label: string; value: number; color: string }

/** Biểu đồ cột có nhãn "N ca" trên đầu; dữ liệu cũng nằm trong bảng bên cạnh nên không phụ thuộc màu. */
export default function ColorsChart({ bars, summary }: { bars: ChartBar[]; summary: string }) {
  return <div role="img" aria-label={summary} className="h-64 w-full">
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={bars} margin={{ top: 28, right: 16, bottom: 4, left: 16 }}>
        <CartesianGrid vertical={false} stroke="var(--color-line)" />
        <XAxis dataKey="label" tickLine={false} axisLine={{ stroke: 'var(--color-line)' }} tick={{ fontSize: 12, fill: 'var(--color-ink-subtle)' }} />
        <YAxis hide domain={[0, (max: number) => max + 1]} />
        <Bar dataKey="value" radius={[6, 6, 0, 0]} maxBarSize={48} isAnimationActive={false}
          shape={(props: { x?: number; y?: number; width?: number; height?: number; payload?: ChartBar }) => {
            const { x = 0, y = 0, width = 0, height = 0, payload } = props;
            return <rect x={x} y={y} width={width} height={height} rx={6} fill={payload?.color ?? 'var(--color-primary)'} />;
          }}>
          <LabelList dataKey="value" position="top" formatter={(value: unknown) => `${value} ca`} style={{ fontSize: 12, fontWeight: 700, fill: 'var(--color-ink)' }} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  </div>;
}

import { Bar, BarChart, CartesianGrid, LabelList, ResponsiveContainer, XAxis, YAxis } from 'recharts';

export interface HistogramBin { colors: number; count: number; marker?: 'dsatur' | 'welsh_powell' }

const markerStyle = {
  dsatur: { label: 'DSATUR', color: 'var(--color-primary)' },
  welsh_powell: { label: 'Welsh–Powell', color: '#7951c6' },
} as const;

const colorOf = (bin: HistogramBin) => (bin.marker ? markerStyle[bin.marker].color : 'var(--color-primary)');

/** Biểu đồ phân bố: trục ngang là số ca, nhãn trên cột là số lần; DSATUR và Welsh–Powell được ghi dưới cột tương ứng. */
export default function HistogramChart({ bins, summary }: { bins: HistogramBin[]; summary: string }) {
  return <div role="img" aria-label={summary} className="h-72 w-full">
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={bins} margin={{ top: 28, right: 16, bottom: 8, left: 16 }}>
        <CartesianGrid vertical={false} stroke="var(--color-line)" />
        <XAxis dataKey="colors" tickLine={false} axisLine={{ stroke: 'var(--color-line)' }} height={48}
          tick={props => {
            const { x, y, payload } = props as { x: number; y: number; payload: { value: number } };
            const bin = bins.find(item => item.colors === payload.value);
            return <g transform={`translate(${x},${y})`}>
              <text y={16} textAnchor="middle" fontSize={12} fill="var(--color-ink-subtle)">{payload.value} ca</text>
              {bin?.marker && <text y={32} textAnchor="middle" fontSize={12} fontWeight={700} fill={markerStyle[bin.marker].color}>{markerStyle[bin.marker].label}</text>}
            </g>;
          }} />
        <YAxis hide domain={[0, (max: number) => Math.max(max, 1) * 1.1]} />
        <Bar dataKey="count" maxBarSize={48} isAnimationActive={false}
          shape={(props: { x?: number; y?: number; width?: number; height?: number; payload?: HistogramBin }) => {
            const { x = 0, y = 0, width = 0, height = 0, payload } = props;
            return <rect x={x} y={y} width={width} height={Math.max(height, 2)} rx={6} fill={payload ? colorOf(payload) : 'var(--color-primary)'} />;
          }}>
          <LabelList dataKey="count" position="top" formatter={(value: unknown) => `${value} lần`} style={{ fontSize: 12, fontWeight: 700, fill: 'var(--color-ink)' }} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  </div>;
}

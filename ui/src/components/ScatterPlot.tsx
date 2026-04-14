import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

interface ScatterPlotProps {
  data: {
    exhaustion_dist: number;
    alpha_7d: number;
    signal_ts: number;
  }[];
  onHover?: (ts: number | null) => void;
}

export const ScatterPlot = ({ data, onHover }: ScatterPlotProps) => {
  return (
    <div style={{ width: '100%', minHeight: '300px', height: '300px', background: '#1a1a1a', padding: '10px', borderRadius: '8px' }}>
      <h3 style={{ color: '#fff', fontSize: '0.9rem', marginBottom: '10px' }}>Exhaustion vs Alpha</h3>
      <ResponsiveContainer width="100%" height="90%">
        <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" />
          <XAxis
            type="number"
            dataKey="exhaustion_dist"
            name="Exhaustion"
            label={{ value: 'Exhaustion', position: 'insideBottom', offset: -5, fill: '#888', fontSize: 10 }}
            stroke="#555"
          />
          <YAxis
            type="number"
            dataKey="alpha_7d"
            name="Alpha 7d"
            label={{ value: 'Alpha 7d', angle: -90, position: 'insideLeft', fill: '#888', fontSize: 10 }}
            stroke="#555"
          />
          <Tooltip
            cursor={{ strokeDasharray: '3 3' }}
            contentStyle={{ background: '#111827', border: '1px solid #333', fontSize: '10px' }}
          />
          <Scatter
            name="Signals"
            data={data}
            onMouseMove={(e: any) => e && onHover && onHover(e.activePayload?.[0]?.payload?.signal_ts || e.signal_ts)}
            onMouseLeave={() => onHover && onHover(null)}
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.alpha_7d < 0 ? '#ef4444' : '#10b981'} />
            ))}
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
};

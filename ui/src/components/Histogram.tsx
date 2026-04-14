import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { useMemo } from 'react';

interface HistogramProps {
  data: number[];
}

export const Histogram = ({ data }: HistogramProps) => {
  // Create bins for histogram
  const bins = useMemo(() => {
    if (data.length === 0) return [];
    const min = Math.min(...data);
    const max = Math.max(...data);
    const binCount = 20;
    const step = (max - min) / binCount;
    
    const result = Array.from({ length: binCount }, (_, i) => ({
      bin: min + i * step,
      count: 0
    }));

    data.forEach(val => {
      const index = Math.min(Math.floor((val - min) / step), binCount - 1);
      result[index].count++;
    });

    return result;
  }, [data]);

  return (
    <div style={{ width: '100%', minHeight: '300px', height: '300px', background: '#111827', padding: '10px', borderRadius: '12px', border: '1px solid #1f2937' }}>
      <h3 style={{ color: '#fff', fontSize: '0.9rem', marginBottom: '10px', fontWeight: 600 }}>Alpha Distribution</h3>
      <ResponsiveContainer width="100%" height="90%">
        <BarChart data={bins} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" vertical={false} />
          <XAxis 
            dataKey="bin" 
            tickFormatter={(val) => val.toFixed(2)} 
            stroke="#555" 
            fontSize={10}
          />
          <YAxis stroke="#555" fontSize={10} />
          <Tooltip 
            contentStyle={{ background: '#111827', border: '1px solid #333', fontSize: '10px' }}
            labelFormatter={(val) => `Alpha: ${Number(val).toFixed(4)}`}
          />
          <Bar dataKey="count">
            {bins.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.bin < 0 ? '#ef4444' : '#10b981'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

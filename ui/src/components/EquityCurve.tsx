import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { format } from 'date-fns';

interface EquityCurveProps {
  data: {
    time: number;
    value: number;
  }[];
}

export const EquityCurve = ({ data }: EquityCurveProps) => {
  return (
    <div style={{ width: '100%', minHeight: '300px', height: '300px', background: '#1a1a1a', padding: '10px', borderRadius: '8px' }}>
      <h3 style={{ color: '#fff', fontSize: '0.9rem', marginBottom: '10px' }}>Signal Equity Curve</h3>
      <ResponsiveContainer width="100%" height="90%">
        <LineChart data={data} margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis 
            dataKey="time" 
            stroke="#888" 
            tickFormatter={(unixTime) => format(new Date(unixTime * 1000), 'MMM d')}
          />
          <YAxis stroke="#888" domain={['auto', 'auto']} />
          <Tooltip 
            labelFormatter={(unixTime) => format(new Date(unixTime as number * 1000), 'yyyy-MM-dd')}
            contentStyle={{ backgroundColor: '#1a1a1a', border: '1px solid #444', color: '#fff' }}
          />
          <Line 
            type="monotone" 
            dataKey="value" 
            stroke="#ff9800" 
            dot={false} 
            strokeWidth={2}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

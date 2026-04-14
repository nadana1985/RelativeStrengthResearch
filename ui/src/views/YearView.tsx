import { useQuery } from '@tanstack/react-query';
import { l6Queries } from '../api/l6';
import { useL6Navigation } from '../hooks/useL6Navigation';

export const YearView = () => {
  const { selectedYear, setMonth } = useL6Navigation();
  const year = selectedYear || 2026;
  const { data, isLoading } = useQuery(l6Queries.year(year));

  if (isLoading) return <div className="loading">Loading Year {year}...</div>;

  return (
    <div className="year-grid">
      {data?.months.map((m) => (
        <div
          key={m.month}
          className="month-tile"
          onClick={() => setMonth(selectedYear, m.month)}
          // Heatmap: Color intensity by mean_dominance
          style={{
            backgroundColor: `rgba(16, 185, 129, ${m.mean_dominance})`,
            cursor: 'pointer',
            padding: '24px',
            borderRadius: '8px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
          }}
        >
          <span style={{ fontSize: '1.2rem', fontWeight: 700 }}>{m.month}</span>
          <span style={{ fontSize: '0.8rem', opacity: 0.8 }}>Top: {m.top_asset}</span>
          <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>{(m.mean_dominance * 100).toFixed(0)}%</span>
        </div>
      ))}
    </div>
  );
};

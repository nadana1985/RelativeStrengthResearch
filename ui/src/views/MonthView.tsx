import { useQuery, useQueryClient } from '@tanstack/react-query';
import { l6Queries } from '../api/l6';
import { useL6Navigation } from '../hooks/useL6Navigation';
import { format, parseISO } from 'date-fns';

export const MonthView = () => {
  const { selectedYear, selectedMonth, setDay } = useL6Navigation();
  const queryClient = useQueryClient();
  const { data, isLoading } = useQuery(l6Queries.month(selectedYear, selectedMonth));

  const handleDayHover = (date: string) => {
    // Prefetch Level: Month -> Day (Instant Focus)
    queryClient.prefetchQuery(l6Queries.day(date));
  };

  if (isLoading) return <div className="loading">Loading {selectedYear}-{selectedMonth}...</div>;

  return (
    <div className="month-calendar">
      {data?.days.map((d) => (
        <div
          key={d.date}
          className="calendar-tile"
          onClick={() => setDay(d.date)}
          onMouseEnter={() => handleDayHover(d.date)}
          style={{
            cursor: 'pointer',
            padding: '12px',
            border: '1px solid rgba(255, 255, 255, 0.05)',
            transition: 'background-color 0.2s',
          }}
        >
          <div style={{ fontSize: '0.8rem', opacity: 0.6 }}>{format(parseISO(d.date), 'MM-dd')}</div>
          
          <div className="leaders">
            {/* Symbol display limit (Top 3) */}
            {d.leaders.slice(0, 3).map((l) => (
              <div key={l.symbol} style={{ fontSize: '0.8rem', fontWeight: 600 }}>
                {l.symbol}
              </div>
            ))}
            {d.leaders.length > 3 && (
              <div style={{ fontSize: '0.6rem', opacity: 0.4 }}>+{d.leaders.length - 3} more</div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

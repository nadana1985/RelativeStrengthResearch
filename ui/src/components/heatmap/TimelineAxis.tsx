import { useMemo } from 'react';
import type { HeatmapCell } from '../../api/l6';

interface TimelineAxisProps {
  cells: HeatmapCell[];
  scrollOffset: number;
  cellWidth: number;
}

export const TimelineAxis = ({ cells, scrollOffset, cellWidth }: TimelineAxisProps) => {
  const monthMarkers = useMemo(() => {
    const markers: { date: string, x: number }[] = [];
    let lastMonth = '';

    cells.forEach((cell, i) => {
      const date = new Date(cell.timestamp);
      const currentMonth = date.toLocaleString('default', { month: 'short', year: 'numeric' });

      if (currentMonth !== lastMonth) {
        markers.push({ date: currentMonth, x: i * cellWidth });
        lastMonth = currentMonth;
      }
    });

    return markers;
  }, [cells, cellWidth]);

  return (
    <div className="relative h-6 mb-2 overflow-hidden bg-black/20 rounded-md border-b border-white/5">
      <div 
        className="absolute inset-0 flex items-end pb-1"
        style={{ transform: `translateX(-${scrollOffset}px)` }}
      >
        {monthMarkers.map((marker, idx) => (
          <div 
            key={idx} 
            className="absolute whitespace-nowrap pl-2 border-l border-white/20 h-full flex items-center"
            style={{ left: `${marker.x}px` }}
          >
            <span className="text-[9px] font-black text-white/50 tracking-tighter uppercase">
              {marker.date}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

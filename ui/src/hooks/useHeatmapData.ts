import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { l6Queries } from '../api/l6';
import type { HeatmapCell } from '../api/l6';

export type ZoomLevel = 'DAILY' | 'COMPRESSED' | 'WEEKLY';

const STRIDE_MAP: Record<ZoomLevel, number> = {
  DAILY: 1,
  COMPRESSED: 3,
  WEEKLY: 7,
};

export const useHeatmapData = (symbol: string, zoomLevel: ZoomLevel) => {
  const query = useQuery(l6Queries.heatmap(symbol));

  const sampledData = useMemo(() => {
    if (!query.data?.data.cells) return [];

    const cells = query.data.data.cells;
    const stride = STRIDE_MAP[zoomLevel];

    if (stride === 1) return cells;

    // DETERMINISTIC SAMPLING: Pick the last day of each window (stride)
    const result: HeatmapCell[] = [];
    for (let i = 0; i < cells.length; i += stride) {
      const windowEndIndex = Math.min(i + stride - 1, cells.length - 1);
      result.push(cells[windowEndIndex]);
    }
    return result;
  }, [query.data, zoomLevel]);

  // Streak/Trend Calculation (Elite Upgrade 3)
  const dataWithStreaks = useMemo(() => {
     let currentStreakCount = 0;
     let currentStreakState: string | null = null;
     
     return sampledData.map((cell) => {
        if (cell.state === currentStreakState) {
            currentStreakCount++;
        } else {
            currentStreakState = cell.state;
            currentStreakCount = 1;
        }

        return {
            ...cell,
            streak: currentStreakCount
        };
     });
  }, [sampledData]);

  return {
    ...query,
    cells: dataWithStreaks,
    meta: query.data?.meta
  };
};

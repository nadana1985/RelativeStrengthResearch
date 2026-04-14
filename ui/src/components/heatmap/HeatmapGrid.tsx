import { useRef, useState, useEffect } from 'react';
import { useVirtualizer } from '@tanstack/react-virtual';
import type { HeatmapCell as CellType } from '../../api/l6';
import { HeatmapCell } from './HeatmapCell';
import { TimelineAxis } from './TimelineAxis';

interface HeatmapGridProps {
  cells: (CellType & { streak?: number })[];
  onCellClick: (cell: CellType) => void;
  selectedCellTimestamp: number | null;
}

const CELL_SIZE = 24; // Fix 4: Consolidated constant

export const HeatmapGrid = ({ cells, onCellClick, selectedCellTimestamp }: HeatmapGridProps) => {
  const parentRef = useRef<HTMLDivElement>(null);
  const [scrollOffset, setScrollOffset] = useState(0);

  const virtualizer = useVirtualizer({
    count: cells.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => CELL_SIZE,
    horizontal: true,
    overscan: 20,
  });

  const totalSize = virtualizer.getTotalSize();

  // Track scroll position for TimelineAxis synchronization and handle wheel scroll
  useEffect(() => {
    const parent = parentRef.current;
    if (!parent) return;

    const handleScroll = () => {
      setScrollOffset(parent.scrollLeft);
    };

    // Convert vertical scroll to horizontal scroll
    const handleWheel = (e: WheelEvent) => {
      // Only intercept if we're scrolling vertically to avoid interfering with trackpads that support 2D scrolling
      if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
        e.preventDefault();
        parent.scrollLeft += e.deltaY;
      }
    };

    parent.addEventListener('scroll', handleScroll, { passive: true });
    parent.addEventListener('wheel', handleWheel, { passive: false });
    return () => {
      parent.removeEventListener('scroll', handleScroll);
      parent.removeEventListener('wheel', handleWheel);
    };
  }, []);

  // Auto-scroll to end (most recent data) on initial load
  useEffect(() => {
    if (cells.length > 0 && parentRef.current) {
      // Small timeout to allow virtualizer to calculate totalSize
      setTimeout(() => {
        if (parentRef.current) {
          virtualizer.scrollToIndex(cells.length - 1, { align: 'end' });
        }
      }, 50);
    }
  }, [cells.length]);

  return (
    <div className="flex flex-col w-full h-full bg-[#0b0f14]/80 p-6 rounded-2xl border border-white/5 shadow-2xl overflow-hidden backdrop-blur-xl">
      <TimelineAxis 
        cells={cells} 
        scrollOffset={scrollOffset} 
        cellWidth={CELL_SIZE}
      />
      
      {/* Fix 1: Properly defined scroll container with increased height for scrollbar */}
      <div 
        ref={parentRef} 
        className="w-full h-20 overflow-x-auto overflow-y-hidden relative custom-scrollbar"
      >
        {/* Fix 2: Explicit width and height for virtualization context */}
        <div 
          className="relative" 
          style={{ 
            width: `${totalSize}px`,
            height: '100%' 
          }}
        >
          {virtualizer.getVirtualItems().map((virtualItem) => (
            <div
              key={virtualItem.key}
              className="absolute top-0 bottom-0 py-1"
              style={{
                left: `${virtualItem.start}px`,
                width: `${CELL_SIZE - 4}px`, // Fixed width using constant
              }}
            >
              <HeatmapCell 
                cell={cells[virtualItem.index]} 
                onClick={onCellClick}
                isSelected={selectedCellTimestamp === cells[virtualItem.index].timestamp}
              />
            </div>
          ))}
        </div>
      </div>
      
      <div className="flex justify-between items-center mt-6 py-2 border-t border-white/5 text-[10px] text-white/20 uppercase font-black tracking-widest">
        <div className="flex items-center gap-4">
           <span>Timeline Persistence Explorer</span>
           {/* Fix 5: Make zoom obviously real */}
           <span className="bg-white/5 px-2 py-0.5 rounded text-blue-400">Cells: {cells.length}</span>
        </div>
        <span>Window: {cells[0]?.date || '...'} — {cells[cells.length-1]?.date || '...'}</span>
      </div>
    </div>
  );
};

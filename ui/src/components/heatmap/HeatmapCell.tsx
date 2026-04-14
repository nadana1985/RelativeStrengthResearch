import type { HeatmapCell as CellType } from '../../api/l6';
import { Tooltip } from './Tooltip';

interface HeatmapCellProps {
  cell: CellType & { streak?: number };
  onClick?: (cell: CellType) => void;
  isSelected?: boolean;
}

export const HeatmapCell = ({ cell, onClick, isSelected }: HeatmapCellProps) => {
  const getBackgroundColor = (state: string) => {
    switch (state) {
      case 'HH': return 'bg-emerald-500';
      case 'HL': return 'bg-emerald-300';
      case 'LH': return 'bg-orange-400';
      case 'LL': return 'bg-red-500';
      default: return 'bg-gray-800';
    }
  };

  const getCTRingColor = (phase: string | null | undefined) => {
    switch (phase) {
      case 'EARLY': return 'ring-purple-500';
      case 'CONFIRMED': return 'ring-blue-500';
      case 'LATE': return 'ring-gray-500';
      default: return '';
    }
  };

  // Streak/Trend persistence (Elite Upgrade 3)
  const isHighPersistence = (cell.streak ?? 0) >= 5;
  const streakClasses = isHighPersistence 
    ? (cell.state === 'HH' ? 'shadow-[0_0_12px_rgba(16,185,129,0.6)] brightness-110' : 
       cell.state === 'LL' ? 'brightness-75 saturate-125 border-red-900 border' : '')
    : '';

  return (
    <Tooltip cell={cell}>
      <div
        onClick={() => onClick?.(cell)}
        className={`
          relative w-full h-full cursor-pointer transition-all duration-150 rounded-[2px]
          ${getBackgroundColor(cell.state)}
          ${cell.ctle.phase ? `ring-1 ring-inset ${getCTRingColor(cell.ctle.phase)} ring-opacity-60` : ''}
          ${streakClasses}
          ${isSelected ? 'ring-2 ring-blue-400 ring-offset-1 ring-offset-black scale-95 z-10' : 'hover:scale-110 hover:z-10'}
        `}
      >
        {/* Transition Marker (Blue dot at top-right) */}
        {cell.is_transition && (
          <div className="absolute top-0.5 right-0.5 w-1.5 h-1.5 bg-blue-500 rounded-full shadow-sm ring-1 ring-black/40" />
        )}
        
        {/* High Persistence Indicator (Subtle overlay icon or pattern) */}
        {isHighPersistence && (
          <div className="absolute inset-0 bg-white/10 opacity-30 pointer-events-none" 
               style={{ backgroundImage: 'radial-gradient(circle, white 1px, transparent 1px)', backgroundSize: '4px 4px' }} 
          />
        )}
      </div>
    </Tooltip>
  );
};

import type { ZoomLevel } from '../../hooks/useHeatmapData';
import { ZoomIn } from 'lucide-react';

interface ControlsProps {
  zoomLevel: ZoomLevel;
  setZoomLevel: (z: ZoomLevel) => void;
  symbol: string;
}

export const Controls = ({ zoomLevel, setZoomLevel, symbol }: ControlsProps) => {
  return (
    <div className="flex flex-wrap items-center justify-between gap-6 p-4 mb-4 bg-surface border border-white/10 rounded-xl">
      <div className="flex flex-col gap-1">
        <h2 className="text-xl font-bold font-display text-white tracking-tight leading-none uppercase">
          {symbol} Heatmap Explorer
        </h2>
        <span className="text-[10px] text-white/30 uppercase tracking-[0.2em] font-black">
          L6 Read Model — Structural Truth
        </span>
      </div>

      <div className="flex items-center gap-3 bg-black/40 p-1.5 rounded-lg border border-white/5">
        <div className="flex items-center gap-2 px-3 text-white/40">
           <ZoomIn size={14} />
           <span className="text-[10px] font-bold uppercase tracking-widest">Zoom Level</span>
        </div>
        
        <div className="flex gap-1">
          {(['DAILY', 'COMPRESSED', 'WEEKLY'] as ZoomLevel[]).map((level) => (
            <button
              key={level}
              onClick={() => setZoomLevel(level)}
              className={`
                px-4 py-1.5 rounded-md text-[10px] font-bold transition-all duration-200
                ${zoomLevel === level 
                  ? 'bg-blue-600 text-white shadow-lg shadow-blue-900/20' 
                  : 'text-white/40 hover:bg-white/5 hover:text-white/60'
                }
              `}
            >
              {level}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

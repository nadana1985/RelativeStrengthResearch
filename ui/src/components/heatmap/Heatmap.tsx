import { useState } from 'react';
import type { ZoomLevel } from '../../hooks/useHeatmapData';
import { useHeatmapData } from '../../hooks/useHeatmapData';
import { Controls } from './Controls';
import { HeatmapGrid } from './HeatmapGrid';
import { Legend } from './Legend';
import type { HeatmapCell as CellType } from '../../api/l6';
import { X, TrendingUp, TrendingDown, Clock, Activity } from 'lucide-react';

interface HeatmapProps {
  symbol: string;
}

export const HeatmapView = ({ symbol }: HeatmapProps) => {
  const [zoomLevel, setZoomLevel] = useState<ZoomLevel>('DAILY');
  const [selectedCell, setSelectedCell] = useState<CellType | null>(null);

  const { cells, isLoading, isError, error } = useHeatmapData(symbol, zoomLevel);

  if (isLoading) return <div className="loading">Initializing Structural Truth...</div>;
  if (isError) return <div className="error-panel">Error fetching heatmap: {error?.message}</div>;

  return (
    <div className="flex flex-col w-full h-[calc(100vh-140px)] gap-6 p-4 animate-in fade-in duration-500 overflow-hidden">
      <Controls 
        symbol={symbol} 
        zoomLevel={zoomLevel} 
        setZoomLevel={setZoomLevel} 
      />

      <HeatmapGrid 
        cells={cells} 
        onCellClick={setSelectedCell}
        selectedCellTimestamp={selectedCell?.timestamp ?? null}
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
           <Legend />
        </div>
        
        {/* Expanded Analysis Panel (Elite Upgrade 4) */}
        {selectedCell && (
          <div className="bg-surface/80 border border-blue-500/30 rounded-xl p-5 shadow-inner backdrop-blur-xl animate-in slide-in-from-right duration-300 relative overflow-hidden">
             <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/5 blur-3xl rounded-full translate-x-12 -translate-y-12" />
             
             <button 
                onClick={() => setSelectedCell(null)}
                className="absolute top-4 right-4 p-1 rounded-full bg-white/5 hover:bg-white/10 text-white/50 hover:text-white"
             >
               <X size={16} />
             </button>

             <div className="flex flex-col h-full gap-4 relative">
                <div className="flex items-center gap-3">
                   <div className={`p-2 rounded-lg ${
                     selectedCell.state === 'HH' ? 'bg-emerald-500/20 text-emerald-500' :
                     selectedCell.state === 'HL' ? 'bg-emerald-300/20 text-emerald-300' :
                     selectedCell.state === 'LH' ? 'bg-orange-500/20 text-orange-500' :
                     'bg-red-500/20 text-red-500'
                   }`}>
                      {selectedCell.state === 'HH' || selectedCell.state === 'HL' ? <TrendingUp size={24} /> : <TrendingDown size={24} />}
                   </div>
                   <div className="flex flex-col">
                      <span className="text-sm font-black text-white">{selectedCell.state} — Structural Reality</span>
                      <span className="text-[11px] text-white/40">{selectedCell.date} (UTC)</span>
                   </div>
                </div>

                <div className="grid grid-cols-2 gap-3 mt-2">
                   <div className="p-3 bg-black/40 rounded-lg border border-white/5">
                      <div className="flex items-center gap-2 mb-1 opacity-40">
                         <Activity size={12} />
                         <span className="text-[9px] font-bold uppercase tracking-wider">Regime Phase</span>
                      </div>
                      <span className="text-xs font-black text-white/90">{selectedCell.ctle.phase ?? 'UNDISCOVERED'}</span>
                   </div>
                   <div className="p-3 bg-black/40 rounded-lg border border-white/5">
                      <div className="flex items-center gap-2 mb-1 opacity-40">
                         <Clock size={12} />
                         <span className="text-[9px] font-bold uppercase tracking-wider">Historical Age</span>
                      </div>
                      <span className="text-xs font-black text-white/90">{selectedCell.ctle.delta_t ?? 0} days</span>
                   </div>
                </div>

                {selectedCell.event && (
                   <div className="p-4 bg-emerald-500/5 rounded-lg border border-emerald-500/20 mt-2">
                      <div className="text-[10px] text-emerald-500 font-black uppercase mb-1">Active Structural Event</div>
                      <div className="text-xs text-white/80 font-mono break-all leading-relaxed tracking-tighter">
                         {selectedCell.event}
                      </div>
                   </div>
                )}
             </div>
          </div>
        )}
      </div>
    </div>
  );
};

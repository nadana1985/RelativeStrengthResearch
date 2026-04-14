import React from 'react';

interface CycleGaugeProps {
  currentPrice: number;
  ath: number;
  atl: number;
  positionPercent: number; 
  drawdown: number;
  recovery: number;
  daysSinceAth: number;
  daysSinceAtl: number;
}

export const CycleGauge: React.FC<CycleGaugeProps> = ({
  currentPrice,
  ath,
  atl,
  positionPercent,
  drawdown,
  recovery,
  daysSinceAth,
  daysSinceAtl
}) => {
  return (
    <div className="glass-strong rounded-3xl p-10 flex flex-col gap-10 shadow-3xl relative overflow-hidden group">
      {/* Decorative Background Glows */}
      <div className="absolute -top-32 -right-32 w-64 h-64 bg-emerald-500/5 blur-[120px] pointer-events-none" />
      <div className="absolute -bottom-32 -left-32 w-64 h-64 bg-cyan-500/5 blur-[120px] pointer-events-none" />

      <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6 text-center md:text-left">
        <div className="flex flex-col gap-2">
          <div className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            <h2 className="text-xl font-bold font-display text-white tracking-tight uppercase">
              Full Spectrum Market Position
            </h2>
          </div>
          <p className="text-sm text-slate-500 font-mono font-bold tracking-[0.15em]">
            <span className="text-emerald-400">{positionPercent.toFixed(1)}%</span> OF HISTORICAL EXPANSION
          </p>
        </div>
        <div className="flex flex-col items-end gap-1.5 bg-white/5 p-4 rounded-2xl border border-white/5">
           <span className="text-[10px] text-slate-500 font-black uppercase tracking-widest">Global Current Median</span>
           <span className="text-3xl font-mono font-black text-emerald-400 tracking-tighter">
             ${currentPrice.toLocaleString(undefined, { minimumFractionDigits: 4 })}
           </span>
        </div>
      </div>

      {/* The Premium Track */}
      <div className="relative pt-12 pb-6 px-2">
        {/* Bounds Badges (Glassmorphism) */}
        <div className="absolute -top-4 left-0 flex flex-col">
           <div className="glass px-3 py-1 rounded-full border border-white/10 mb-2">
              <span className="text-[10px] font-black text-slate-400 uppercase tracking-tighter">Cycle Floor (ATL)</span>
           </div>
           <span className="text-lg font-mono font-black text-slate-300 ml-2">${atl}</span>
        </div>
        <div className="absolute -top-4 right-0 flex flex-col items-end">
           <div className="glass px-3 py-1 rounded-full border border-white/10 mb-2">
              <span className="text-[10px] font-black text-slate-400 uppercase tracking-tighter">Cycle Ceiling (ATH)</span>
           </div>
           <span className="text-lg font-mono font-black text-slate-300 mr-2">${ath}</span>
        </div>

        {/* Track Implementation */}
        <div className="h-5 w-full bg-black/80 rounded-full border border-white/10 shadow-2xl overflow-visible relative mt-12">
          {/* Main Gradient Fill (Tri-tone) */}
          <div 
            className="absolute top-0 left-0 h-full rounded-full transition-all duration-1000 ease-out"
            style={{ 
              width: `${positionPercent}%`,
              background: 'linear-gradient(90deg, #10b981 0%, #06b6d4 50%, #3b82f6 100%)',
              boxShadow: 'inset 0 0 15px rgba(255, 255, 255, 0.1)'
            }}
          />
          
          {/* Glowing Indicator Pill (Large) */}
          <div 
            className="absolute top-1/2 -translate-y-1/2 -ml-3 w-6 h-10 bg-white rounded-full transition-all duration-1000 ease-out z-10 shadow-[0_0_30px_#10b981,0_0_60px_#06b6d4] border-4 border-emerald-400 flex items-center justify-center"
            style={{ left: `${positionPercent}%` }}
          >
             <div className="w-1 h-4 bg-emerald-500 rounded-full" />
          </div>

          {/* Scale Markers */}
          <div className="absolute -bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center">
             <div className="w-[1px] h-3 bg-slate-800 mb-2" />
             <span className="text-[10px] font-black text-slate-700 uppercase italic tracking-widest whitespace-nowrap">Equilibrium Meridian</span>
          </div>
        </div>
      </div>

      {/* Disparity Grid (High Contrast) */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-10 mt-6 pt-10 border-t border-white/5">
        <div className="flex flex-col gap-6">
           <div className="flex justify-between items-center group/item p-4 bg-red-500/5 rounded-2xl border border-red-500/10 hover:border-red-500/30 transition-all">
              <div className="flex flex-col">
                 <span className="text-[11px] font-black text-slate-500 uppercase tracking-widest leading-none mb-1">Price Drawdown</span>
                 <span className="text-[9px] text-red-500/60 font-mono font-bold">From All-Time High</span>
              </div>
              <span className="text-2xl font-mono font-black text-red-500">-{drawdown.toFixed(2)}%</span>
           </div>
           <div className="flex justify-between items-center group/item p-4 bg-emerald-500/5 rounded-2xl border border-emerald-500/10 hover:border-emerald-500/30 transition-all">
              <div className="flex flex-col">
                 <span className="text-[11px] font-black text-slate-500 uppercase tracking-widest leading-none mb-1">Floor Recovery</span>
                 <span className="text-[9px] text-emerald-500/60 font-mono font-bold">From All-Time Low</span>
              </div>
              <span className="text-2xl font-mono font-black text-emerald-500">+{recovery.toFixed(2)}%</span>
           </div>
        </div>
        <div className="flex flex-col gap-6 border-l border-white/5 pl-10">
           <div className="flex justify-between items-center group/item p-4 bg-white/5 rounded-2xl border border-white/10 hover:border-white/20 transition-all">
              <span className="text-[11px] font-black text-slate-500 uppercase tracking-widest">Days Since Peak</span>
              <span className="text-2xl font-mono font-black text-slate-200">{daysSinceAth}d</span>
           </div>
           <div className="flex justify-between items-center group/item p-4 bg-white/5 rounded-2xl border border-white/10 hover:border-white/20 transition-all">
              <span className="text-[11px] font-black text-slate-500 uppercase tracking-widest">Days Since Floor</span>
              <span className="text-2xl font-mono font-black text-slate-200">{daysSinceAtl}d</span>
           </div>
        </div>
      </div>
    </div>
  );
};

import React from 'react';

interface YearlyData {
  high: number;
  low: number;
  high_ts: number;
  low_ts: number;
}

interface YearlyTimelineProps {
  yearly: Record<string, YearlyData>;
  ath: number;
  atl: number;
  selectedYear: number;
}

export const YearlyTimeline: React.FC<YearlyTimelineProps> = ({
  yearly,
  ath,
  atl,
  selectedYear
}) => {
  const years = Object.keys(yearly).sort((a, b) => parseInt(a) - parseInt(b));
  const globalRange = ath - atl;

  return (
    <div className="flex flex-col gap-6 mt-8 mb-4 animate-slide-up" style={{ animationDelay: '500ms' }}>
      <div className="flex items-center gap-4 px-2">
        <h3 className="text-sm font-black font-display text-slate-500 uppercase tracking-[0.3em]">
          Historical Expansion Mapping
        </h3>
        <div className="h-[1px] flex-1 bg-white/10" />
      </div>

      <div className="flex gap-6 overflow-x-auto pb-8 pt-4 custom-scrollbar snap-x snap-mandatory px-2">
        {years.map((yearStr) => {
          const year = parseInt(yearStr);
          const data = yearly[yearStr];
          const isActive = year === selectedYear;
          
          const lowPct = ((data.low - atl) / globalRange) * 100;
          const highPct = ((data.high - atl) / globalRange) * 100;
          const barWidth = highPct - lowPct;

          const isDecline = data.low_ts > data.high_ts;
          const first = !isDecline 
            ? { label: 'Low Floor', price: data.low, ts: data.low_ts, color: 'text-blue-400', align: 'items-start' }
            : { label: 'High Water', price: data.high, ts: data.high_ts, color: 'text-emerald-400', align: 'items-start' };
          const second = !isDecline
            ? { label: 'High Water', price: data.high, ts: data.high_ts, color: 'text-emerald-400', align: 'items-end' }
            : { label: 'Low Floor', price: data.low, ts: data.low_ts, color: 'text-blue-400', align: 'items-end' };

          return (
            <div 
              key={yearStr}
              className={`min-w-[180px] md:min-w-[220px] flex-shrink-0 glass rounded-2xl p-6 flex flex-col gap-6 transition-all duration-500 snap-start relative group
                ${isActive 
                  ? 'ring-2 ring-emerald-500 ring-offset-2 ring-offset-[#0a0a0a] scale-105 bg-emerald-500/10 border-emerald-500/30' 
                  : 'hover:bg-white/5 hover:border-white/15 hover:-translate-y-2 border-white/5'}
              `}
            >
              <div className="flex justify-between items-center">
                <span className={`text-2xl font-black font-mono tracking-tighter ${isActive ? 'text-white' : 'text-slate-500'}`}>
                  {yearStr}
                </span>
                {isActive && (
                  <span className="text-[9px] font-black bg-emerald-500 text-black px-2 py-0.5 rounded-full shadow-[0_0_15px_#10b981]">
                    ACTIVE
                  </span>
                )}
              </div>

              <div className="flex flex-col gap-4">
                <div className="flex justify-between items-end text-[11px] font-mono font-black">
                  <div className={`flex flex-col ${first.align}`}>
                    <span className="text-[9px] text-slate-600 uppercase font-black tracking-tighter mb-0.5">{first.label}</span>
                    <span className={`${first.color} group-hover:opacity-80 transition-opacity`}>
                      ${first.price.toLocaleString(undefined, { maximumFractionDigits: 4 })}
                    </span>
                    <span className="text-[8px] text-slate-500 font-bold mt-1">
                      {new Date(first.ts).toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' })}
                    </span>
                  </div>
                  <div className={`flex flex-col ${second.align} text-right`}>
                    <span className="text-[9px] text-slate-600 uppercase font-black tracking-tighter mb-0.5">{second.label}</span>
                    <span className={`${second.color} group-hover:opacity-80 transition-opacity`}>
                      ${second.price.toLocaleString(undefined, { maximumFractionDigits: 4 })}
                    </span>
                    <span className="text-[8px] text-slate-500 font-bold mt-1">
                      {new Date(second.ts).toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' })}
                    </span>
                  </div>
                </div>
                
                {/* Visual Range Bar (Precision Gradient) */}
                <div className="h-2 w-full bg-black/60 rounded-full overflow-hidden relative shadow-inner border border-white/5">
                   <div 
                    className={`absolute h-full rounded-full transition-all duration-1000 
                      ${isActive 
                        ? 'bg-gradient-to-r from-blue-500 via-cyan-500 to-emerald-500' 
                        : isDecline ? 'bg-gradient-to-r from-red-500 to-orange-500' : 'bg-slate-700'}`}
                    style={{ left: `${lowPct}%`, width: `${Math.max(barWidth, 3)}%` }}
                   />
                </div>
              </div>

              <div className="flex flex-col gap-1 pt-4 border-t border-white/5">
                 <span className="text-[10px] font-black text-slate-600 uppercase tracking-widest">
                   {isDecline ? 'Contraction Delta' : 'Expansion Delta'}
                 </span>
                 <div className="flex items-center gap-2">
                    <span className={`text-sm font-mono font-black ${isDecline ? 'text-red-400' : isActive ? 'text-emerald-400' : 'text-slate-300'}`}>
                      {((data.high / data.low - 1) * 100).toFixed(1)}%
                    </span>
                    <div className={`w-1.5 h-1.5 rounded-full ${isDecline ? 'bg-red-500 animate-pulse' : isActive ? 'bg-emerald-500 animate-pulse' : 'bg-slate-700'}`} />
                 </div>
              </div>

              {/* Decorative Accent for active year */}
              {isActive && (
                <div className="absolute -bottom-1 left-1/2 -translate-x-1/2 w-1/2 h-[1px] bg-gradient-to-r from-transparent via-emerald-500 to-transparent shadow-[0_0_10px_#10b981]" />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

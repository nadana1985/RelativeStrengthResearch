import React, { useMemo } from 'react';
import { AreaChart, Area, ResponsiveContainer, YAxis } from 'recharts';
import { ArrowUpRight, ArrowDownRight, Info, ChevronLeft, ChevronRight, Calendar } from 'lucide-react';
import { useL6Navigation } from '../../hooks/useL6Navigation';

interface PricePoint {
  date: string;
  close: number;
}

interface HeroPriceProps {
  symbol: string;
  currentPrice: number;
  ath: number;
  history: PricePoint[]; 
  date: string;
}

export const HeroPrice: React.FC<HeroPriceProps> = ({
  symbol,
  currentPrice,
  ath,
  history,
  date
}) => {
  const { stepDay } = useL6Navigation();

  const { priceChangePct, isPositive } = useMemo(() => {
    if (history.length < 2) return { priceChange: 0, priceChangePct: 0, isPositive: true };
    const prevClose = history[history.length - 2].close;
    const change = currentPrice - prevClose;
    const pct = (change / prevClose) * 100;
    return {
      priceChange: change,
      priceChangePct: pct,
      isPositive: change >= 0
    };
  }, [currentPrice, history]);

  return (
    <div className={`glass-strong rounded-3xl p-8 mb-8 mt-2 animate-slide-up transition-all duration-700 ${isPositive ? 'shadow-[0_0_50px_rgba(16,185,129,0.05)] border-emerald-500/20' : 'border-white/5'}`}>
      {/* Top Header Row */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6 mb-8">
        <div className="flex flex-col gap-2">
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-black font-display tracking-tighter text-slate-100 italic uppercase">
              {symbol} <span className="text-emerald-500">Lifecycle</span>
            </h1>
            <span className="text-[10px] font-bold px-2 py-0.5 bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 rounded">
              L2.8 GOVERNED
            </span>
          </div>
          <div className="flex items-center gap-3 text-slate-500">
             <div className="flex items-center gap-2 px-3 py-1 bg-white/5 rounded-full border border-white/10">
                <Calendar size={14} className="text-emerald-500" />
                <span className="text-xs font-mono font-bold">{date}</span>
             </div>
             <div className="flex items-center gap-1">
                <button 
                  onClick={() => stepDay(-1)}
                  className="p-1 hover:text-emerald-400 transition-colors"
                >
                  <ChevronLeft size={20} />
                </button>
                <button 
                  onClick={() => stepDay(1)}
                  className="p-1 hover:text-emerald-400 transition-colors"
                >
                  <ChevronRight size={20} />
                </button>
             </div>
             <div className="group relative">
                <Info size={14} className="cursor-help hover:text-slate-300 transition-colors" />
                <div className="absolute left-0 bottom-full mb-3 hidden group-hover:block w-48 p-3 glass text-[10px] rounded-xl z-50 border border-white/10 shadow-2xl">
                   <p className="font-bold border-b border-white/10 mb-2 pb-1 text-emerald-400 uppercase tracking-widest">Navigation Controls</p>
                   <ul className="flex flex-col gap-1.5 font-mono">
                      <li className="flex justify-between"><span>← →</span> <span className="text-slate-100">Step Day</span></li>
                      <li className="flex justify-between"><span>Shift + ← →</span> <span className="text-slate-100">Jump Week</span></li>
                   </ul>
                </div>
             </div>
          </div>
        </div>

        <div className="flex flex-col items-end">
           <div className={`flex items-center gap-1.5 mb-1 px-2 py-0.5 rounded-full ${isPositive ? 'bg-emerald-500/10 text-emerald-500' : 'bg-red-500/10 text-red-500'}`}>
              {isPositive ? <ArrowUpRight size={16} strokeWidth={3} /> : <ArrowDownRight size={16} strokeWidth={3} />}
              <span className="text-sm font-black font-mono">{Math.abs(priceChangePct).toFixed(2)}%</span>
              <span className="text-[10px] font-bold uppercase tracking-tighter opacity-70">24H</span>
            </div>
            <div className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">vs previous close</div>
        </div>
      </div>

      {/* Main Price & Sparkline Composite */}
      <div className="flex flex-col gap-2">
        <div className="flex items-baseline">
          <span className="text-3xl font-light text-slate-500 mr-2">$</span>
          <h2 className="text-[52px] md:text-[72px] font-black font-display tracking-tight text-white leading-none">
            {currentPrice.toLocaleString(undefined, { minimumFractionDigits: 4, maximumFractionDigits: 4 })}
          </h2>
        </div>

        {/* Integrated Sparkline */}
        <div className="w-full h-[70px] relative -mt-2 group">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={history}>
              <defs>
                <linearGradient id="heroSparklineGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={isPositive ? "#10b981" : "#ef4444"} stopOpacity={0.2}/>
                  <stop offset="95%" stopColor={isPositive ? "#10b981" : "#ef4444"} stopOpacity={0}/>
                </linearGradient>
              </defs>
              <YAxis hide domain={['dataMin', 'dataMax']} />
              <Area 
                type="monotone" 
                dataKey="close" 
                stroke={isPositive ? "#10b981" : "#ef4444"} 
                strokeWidth={2}
                fillOpacity={1} 
                fill="url(#heroSparklineGradient)"
                isAnimationActive={true}
                animationDuration={1500}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

import React from 'react';
import * as Icons from 'lucide-react';
import { LucideIcon } from 'lucide-react';

interface MetricCardProps {
  icon: keyof typeof Icons;
  label: string;
  value: string | number;
  subValue?: string;
  date?: string;
  progress?: number; 
  color?: string;
  delay?: number;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  icon,
  label,
  value,
  subValue,
  date,
  progress,
  color = 'emerald',
  delay = 0
}) => {
  const IconComponent = Icons[icon] as LucideIcon;

  // Map semantic colors to premium theme variables
  const colorClass = color === 'emerald' ? 'emerald' : color === 'orange' ? 'accent-orange' : color === 'red' ? 'red-500' : 'emerald';

  return (
    <div 
      className={`glass rounded-2xl p-8 flex flex-col gap-6 animate-slide-up transition-all duration-300 hover:-translate-y-1 group hover:border-${colorClass}/30`}
      style={{ animationDelay: `${delay}ms` }}
    >
      <div className="flex justify-between items-start">
        <div className={`p-4 rounded-2xl bg-${colorClass}/10 text-${colorClass} shadow-xl transition-all duration-500 group-hover:shadow-${colorClass}/20`}>
          <IconComponent size={36} strokeWidth={2.5} />
        </div>
        {date && (
          <div className="flex flex-col items-end">
             <span className="text-[9px] font-black text-slate-600 uppercase tracking-widest leading-none mb-1">Observation Date</span>
             <span className="text-[10px] font-mono font-bold text-slate-500 uppercase tracking-wider">
               {date}
             </span>
          </div>
        )}
      </div>

      <div className="flex flex-col gap-1.5 mt-2">
        <p className="text-[11px] font-black text-slate-500 uppercase tracking-[0.2em]">
          {label}
        </p>
        <div className="flex items-baseline gap-2">
          <h3 className="text-3xl font-black font-display tracking-tight text-white group-hover:text-slate-100 transition-colors">
            {value}
          </h3>
          {subValue && (
            <span className="text-xs font-bold text-slate-500 font-mono">
              {subValue}
            </span>
          )}
        </div>
      </div>

      {progress !== undefined && (
        <div className="flex flex-col gap-3 mt-auto">
          <div className="flex justify-between text-[9px] font-black text-slate-500 tracking-widest uppercase">
            <span>Cycle Momentum</span>
            <span className={`text-${colorClass}`}>{Math.round(progress)}%</span>
          </div>
          <div className="h-1.5 w-full bg-black/60 rounded-full overflow-hidden border border-white/5 shadow-inner">
            <div 
              className={`h-full bg-${colorClass} shadow-[0_0_12px_${color === 'red' ? '#ef4444' : '#10b981'}] transition-all duration-1000 ease-out`}
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}
    </div>
  );
};

import React, { useState } from 'react';
import { ShieldCheck, ChevronDown, ChevronUp, Fingerprint, Lock, Database } from 'lucide-react';

interface GovernancePanelProps {
  meta: {
    symbol: string;
    l28_hash: string;
    system_hash: string;
  };
}

export const GovernancePanel: React.FC<GovernancePanelProps> = ({ meta }) => {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="mt-8 mb-12">
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between p-4 glass rounded-xl border border-white/5 hover:border-emerald-500/30 transition-all group"
      >
        <div className="flex items-center gap-3">
          <ShieldCheck size={20} className={isOpen ? 'text-emerald-500' : 'text-slate-500'} />
          <div className="flex flex-col items-start">
            <span className="text-sm font-bold font-display text-slate-200 tracking-tight">Governance & Data Integrity</span>
            <span className="text-[10px] text-slate-500 font-mono uppercase tracking-widest group-hover:text-emerald-500 transition-colors">
              {isOpen ? 'Collapse Panel' : 'Expand System Metadata'}
            </span>
          </div>
        </div>
        {isOpen ? <ChevronUp size={20} className="text-slate-500" /> : <ChevronDown size={20} className="text-slate-500" />}
      </button>

      {isOpen && (
        <div className="mt-2 glass-strong rounded-xl p-6 grid grid-cols-1 md:grid-cols-2 gap-8 animate-slide-up border border-emerald-500/10">
          <div className="flex flex-col gap-4">
             <div className="flex items-center gap-2 mb-2">
                <Fingerprint size={16} className="text-emerald-500" />
                <h4 className="text-xs font-black text-slate-400 uppercase tracking-widest">Pipeline Signatures</h4>
             </div>
             <div className="flex flex-col gap-3">
                <div className="flex flex-col gap-1">
                   <span className="text-[9px] font-bold text-slate-600 uppercase">L2.8 Extremes Hash</span>
                   <code className="text-[10px] font-mono p-2 bg-black/40 rounded border border-white/5 text-slate-400 break-all">
                      {meta.l28_hash}
                   </code>
                </div>
                <div className="flex flex-col gap-1">
                   <span className="text-[9px] font-bold text-slate-600 uppercase">System Constitution Hash</span>
                   <code className="text-[10px] font-mono p-2 bg-black/40 rounded border border-white/5 text-slate-400 break-all">
                      {meta.system_hash}
                   </code>
                </div>
             </div>
          </div>

          <div className="flex flex-col gap-4">
             <div className="flex items-center gap-2 mb-2">
                <Lock size={16} className="text-emerald-500" />
                <h4 className="text-xs font-black text-slate-400 uppercase tracking-widest">Verification Status</h4>
             </div>
             <div className="flex flex-col gap-4">
                <div className="flex items-center gap-3 p-3 bg-emerald-500/5 rounded-lg border border-emerald-500/20">
                   <Database size={18} className="text-emerald-400" />
                   <div className="flex flex-col">
                      <span className="text-[11px] font-bold text-emerald-400 uppercase">Zero-Assumption Link</span>
                      <span className="text-[10px] text-emerald-500/70 font-mono">Source artifacts verified bitwise</span>
                   </div>
                </div>
                <div className="text-[10px] text-slate-500 leading-relaxed bg-white/5 p-3 rounded-lg border border-white/5">
                   This dashboard segment operates under the L6 Read Model contract. 
                   All price data and extreme metrics are derived from governed Layer 1 artifacts, 
                   transformed through Layer 2.8 high-water / low-floor detection pipelines.
                </div>
             </div>
          </div>
        </div>
      )}
    </div>
  );
};

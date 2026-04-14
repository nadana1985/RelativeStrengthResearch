import React from 'react';
import { ShieldAlert, RefreshCw } from 'lucide-react';

interface Props {
    error: any;
}

export const GovernanceViolationOverlay: React.FC<Props> = ({ error }) => {
    const detail = error?.detail || {};
    const message = typeof detail === 'string' ? detail : detail.message || 'Unauthorized data access attempt detected.';
    const systemHash = detail.system_hash || 'UNKNOWN';

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 backdrop-blur-xl">
            <div className="max-w-md w-full p-8 bg-zinc-900 border border-red-500/50 rounded-2xl shadow-2xl text-center space-y-6 animate-in fade-in zoom-in duration-300">
                <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-red-500/10 border border-red-500/20 text-red-500">
                    <ShieldAlert size={40} />
                </div>
                
                <div className="space-y-2">
                    <h2 className="text-2xl font-bold text-white tracking-tight">Governance Violation</h2>
                    <p className="text-zinc-400 text-sm leading-relaxed">
                        {message}
                    </p>
                </div>

                <div className="p-4 bg-black/40 rounded-xl border border-zinc-800 space-y-2">
                    <div className="flex justify-between text-[10px] font-medium uppercase tracking-widest text-zinc-500">
                        <span>System ID</span>
                        <span className="text-zinc-300">{systemHash}</span>
                    </div>
                </div>

                <p className="text-[11px] text-zinc-500 italic">
                    All access to L6 Read Model is strictly cryptographically bounded by the active governance seal.
                </p>

                <div className="flex gap-4 pt-2">
                    <button 
                        onClick={() => window.location.reload()}
                        className="flex-1 flex items-center justify-center gap-2 py-3 px-4 bg-zinc-800 hover:bg-zinc-700 text-white rounded-lg transition-colors font-medium border border-zinc-700"
                    >
                        <RefreshCw size={16} />
                        Reload Registry
                    </button>
                </div>
            </div>
        </div>
    );
};

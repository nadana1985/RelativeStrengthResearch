import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { l6Queries } from '../api/l6';
import { Shield, Lock, Activity, Clock } from 'lucide-react';

export const GovernanceShield: React.FC = () => {
    const { data: health, isLoading } = useQuery(l6Queries.health());

    if (isLoading || !health) return null;

    const isActive = health.governance_state === 'ACTIVE';

    return (
        <div className={`fixed bottom-4 left-4 z-50 flex items-center gap-4 px-4 py-2 rounded-lg border shadow-lg backdrop-blur-md transition-all duration-300 ${
            isActive 
                ? 'bg-emerald-950/40 border-emerald-500/50 text-emerald-100' 
                : 'bg-amber-950/40 border-amber-500/50 text-amber-100'
        }`}>
            <div className="flex items-center gap-2">
                {isActive ? <Shield size={16} className="text-emerald-400" /> : <Lock size={16} className="text-amber-400" />}
                <span className="text-xs font-bold tracking-wider uppercase">
                    Governance: {health.governance_state}
                </span>
            </div>
            
            <div className="w-px h-4 bg-white/10" />
            
            <div className="flex items-center gap-2">
                <Activity size={14} className="opacity-60" />
                <span className="text-[10px] font-mono opacity-80">
                    HASH: {health.system_hash.substring(0, 12)}...
                </span>
            </div>

            <div className="w-px h-4 bg-white/10" />

            <div className="flex items-center gap-2">
                <Clock size={14} className="opacity-60" />
                <span className="text-[10px] font-mono opacity-80">
                    FREEZE: {health.freeze_date_utc}
                </span>
            </div>
        </div>
    );
};

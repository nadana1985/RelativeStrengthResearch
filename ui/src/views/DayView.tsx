import React, { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { l6Queries } from '../api/l6';
import { useL6Navigation } from '../hooks/useL6Navigation';
import { AssetTable } from '../components/AssetTable';
import { TableSkeleton } from '../components/VisualElements';
import { RSStructureChart } from '../components/RSStructureChart';
import { MarketExtremes } from '../components/MarketExtremes';
import { GovernanceViolationOverlay } from '../components/GovernanceViolationOverlay';

export const DayView = () => {
  const { selectedDate, stepDay, jumpToNextActive } = useL6Navigation();
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null);

  const { data, isLoading, error } = useQuery(l6Queries.day(selectedDate));
  const { data: healthData } = useQuery(l6Queries.health());

  const rsQuery = useQuery(
    l6Queries.rsStructure(
      selectedSymbol || '',
      healthData?.artifacts?.l2_hash || '',
      healthData?.artifacts?.l26_hash || ''
    )
  );

  const eventsQuery = useQuery(
    l6Queries.structureEvents(
      selectedSymbol || '',
      healthData?.artifacts?.l2_hash || '',
      healthData?.artifacts?.l26_hash || ''
    )
  );
  
  const extremesQuery = useQuery(
    l6Queries.extremes(
        selectedSymbol || '',
        healthData?.artifacts?.l28_hash || ''
    )
  );

  const heatmapQuery = useQuery(
    l6Queries.heatmap(selectedSymbol || '')
  );

  // Keyboard Navigation
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'ArrowLeft') {
        if (e.shiftKey) jumpToNextActive('prev');
        else stepDay(-1);
      } else if (e.key === 'ArrowRight') {
        if (e.shiftKey) jumpToNextActive('next');
        else stepDay(1);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [stepDay, jumpToNextActive]);

  // Global Governance Guard
  const isGovernanceViolation = (error as any)?.status === 403 || (rsQuery.error as any)?.status === 403;
  if (isGovernanceViolation) {
    return <GovernanceViolationOverlay error={(error || rsQuery.error)} />;
  }

  if (isLoading) return <TableSkeleton />;

  if (error) {
    return (
      <div className="error-panel p-8 bg-black/40 border border-red-900/50 rounded-2xl text-center shadow-2xl">
        <h3 className="text-xl font-bold text-red-500 mb-2 font-display">Access Error</h3>
        <p className="text-zinc-400">{(error as any).message || 'No deterministic record found for requested date.'}</p>
        <p className="mt-4 text-[10px] font-mono text-zinc-600 uppercase tracking-[0.2em]">{selectedDate}</p>
      </div>
    );
  }

  if (!data || data.assets.length === 0) {
    return (
      <div className="empty-panel glass p-12 rounded-3xl border border-white/5 mx-auto max-w-2xl text-center">
        <h3 className="text-xl font-bold text-slate-300 font-display mb-2">No data available for this date.</h3>
        <p className="text-slate-500 text-sm italic">This date is likely outside the governed pipeline window.</p>
        <p className="mt-8 text-xs font-mono text-slate-600">{selectedDate}</p>
      </div>
    );
  }

  return (
    <div className="day-view flex flex-col gap-6">
      <header className="view-header px-1">
        <div className="flex flex-col">
          <h2 className="text-sm font-black text-slate-500 uppercase tracking-[0.3em] mb-1">Observation Window</h2>
          <div className="text-4xl font-black font-display tracking-tight text-slate-100 flex items-center gap-4 italic uppercase">
            {selectedDate}
            <div className="badge bg-white/5 border border-white/10 text-slate-400 text-[10px] not-italic px-3 py-1 rounded-full">
              {data.assets.length} ASSETS REGISTERED
            </div>
          </div>
        </div>
      </header>

      {selectedSymbol && (
        <div className="chart-container flex flex-col gap-8 mb-4 animate-slide-up">
          {rsQuery.isLoading ? (
            <div className="h-[480px] glass flex flex-center rounded-2xl animate-pulse text-slate-500 font-medium">
              Initializing structural ribbon...
            </div>
          ) : rsQuery.error ? (
            <div className="error-panel h-[100px] glass">
              <h3 className="text-red-400 font-bold px-4 py-8">RS Alignment Error: {rsQuery.error.message}</h3>
            </div>
          ) : (
            <RSStructureChart 
                data={rsQuery.data?.data || []} 
                symbol={selectedSymbol} 
                events={eventsQuery.data?.events || []}
            />
          )}

          {extremesQuery.data && (
            <MarketExtremes 
              data={extremesQuery.data.data} 
              history={heatmapQuery.data?.cells || []}
              meta={{
                symbol: selectedSymbol,
                l28_hash: extremesQuery.data.meta.l28_hash,
                system_hash: extremesQuery.data.meta.system_hash
              }}
            />
          )}
        </div>
      )}
      
      <div className="mt-4">
        <AssetTable 
          assets={data.assets} 
          selectedSymbol={selectedSymbol || undefined}
          onSelect={(symbol) => setSelectedSymbol(symbol === selectedSymbol ? null : symbol)}
        />
      </div>
    </div>
  );
};

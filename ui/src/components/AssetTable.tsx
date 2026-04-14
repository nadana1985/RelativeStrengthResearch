import React, { useRef } from 'react';
import { useVirtualizer } from '@tanstack/react-virtual';
import { RegimeBadge, StateTag } from './VisualElements';
import type { AssetSummary } from '../api/l6';

interface AssetTableProps {
  assets: AssetSummary[];
  selectedSymbol?: string;
  onSelect: (symbol: string) => void;
}

export const AssetTable: React.FC<AssetTableProps> = ({ assets, selectedSymbol, onSelect }) => {
  const parentRef = useRef<HTMLDivElement>(null);

  const rowVirtualizer = useVirtualizer({
    count: assets.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 48, // 48px row height
    overscan: 5,
  });

  return (
    <div
      ref={parentRef}
      className="asset-table-container"
      style={{
        height: 'calc(100vh - 200px)',
        overflow: 'auto',
        borderRadius: '8px',
        backgroundColor: 'var(--surface)',
      }}
    >
      <div
        style={{
          height: `${rowVirtualizer.getTotalSize()}px`,
          width: '100%',
          position: 'relative',
        }}
      >
        {rowVirtualizer.getVirtualItems().map((virtualRow) => {
          const asset = assets[virtualRow.index];
          
          // Color Priority: Rank (Brightness) is Primary
          const rankBrightness = Math.max(0.2, 1 - (asset.rank - 1) / 100);
          const rowColor = asset.rank <= 5 ? 'var(--rank-bright-green)' : `rgba(255, 255, 255, ${rankBrightness})`;

          const isSelected = asset.symbol === selectedSymbol;

          return (
            <div
              key={virtualRow.key}
              className={`asset-row ${isSelected ? 'selected' : ''}`}
              onClick={() => onSelect(asset.symbol)}
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: `${virtualRow.size}px`,
                transform: `translateY(${virtualRow.start}px)`,
                display: 'grid',
                gridTemplateColumns: '80px 60px 100px 120px 100px 100px 140px',
                alignItems: 'center',
                padding: '0 16px',
                borderBottom: '1px solid rgba(255, 255, 255, 0.05)',
                color: rowColor,
                cursor: 'pointer',
                backgroundColor: isSelected ? 'rgba(59, 130, 246, 0.15)' : 'transparent',
                transition: 'background-color 0.2s',
                zIndex: isSelected ? 1 : 0,
              }}
            >
              <span style={{ fontWeight: isSelected ? 800 : 600 }}>{asset.symbol}</span>
              <span>#{asset.rank}</span>
              <span>{(asset.dominance_percentile * 100).toFixed(1)}%</span>
              <StateTag state={asset.structural_state} />
              <span>{asset.quality_score.toFixed(2)}</span>
              <span>{asset.event_age_days}d</span>
              <RegimeBadge phase={asset.regime_phase} />
            </div>
          );
        })}
      </div>
    </div>
  );
};

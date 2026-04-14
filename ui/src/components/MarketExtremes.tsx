import React, { useMemo } from 'react';
import type { MarketExtremesData } from '../api/l6';
import { HeroPrice } from './dashboard/HeroPrice';
import { MetricCard } from './dashboard/MetricCard';
import { CycleGauge } from './dashboard/CycleGauge';
import { YearlyTimeline } from './dashboard/YearlyTimeline';
import { GovernancePanel } from './dashboard/GovernancePanel';
import { useL6Navigation } from '../hooks/useL6Navigation';

interface MarketExtremesProps {
  data: MarketExtremesData;
  history?: any[]; // Heatmap cells for sparkline
  meta: {
    symbol: string;
    l28_hash: string;
    system_hash: string;
  };
}

export const MarketExtremes: React.FC<MarketExtremesProps> = ({ data, history = [], meta }) => {
  const { selectedYear, selectedDate } = useL6Navigation();

  // Prepare history for sparkline (last 90 days)
  const sparklineHistory = useMemo(() => {
    if (!history || history.length === 0) return [];
    return history.slice(-90).map(cell => ({
      date: cell.date,
      close: cell.ohlc.close
    }));
  }, [history]);

  const formatDate = (ts: number) => {
    return new Date(ts).toLocaleString('en-US', { 
      month: 'short', 
      day: 'numeric',
      year: 'numeric',
      timeZone: 'UTC'
    });
  };

  return (
    <div className="w-full flex flex-col gap-6">
      {/* Hero Section */}
      <HeroPrice 
        symbol={data.symbol}
        currentPrice={data.current_price}
        ath={data.ath}
        history={sparklineHistory}
        date={selectedDate}
      />

      {/* Primary Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard 
          icon="TrendingUp"
          label="All-Time High"
          value={`$${data.ath.toLocaleString()}`}
          date={formatDate(data.ath_timestamp)}
          progress={100 - (data.days_since_ath / 1000) * 100} // Dummy progress for visual flair
          color="emerald"
          delay={100}
        />
        <MetricCard 
          icon="TrendingDown"
          label="All-Time Low"
          value={`$${data.atl.toLocaleString()}`}
          date={formatDate(data.atl_timestamp)}
          progress={100 - (data.days_since_atl / 1000) * 100}
          color="orange"
          delay={200}
        />
        <MetricCard 
          icon="ArrowDownRight"
          label="ATH Drawdown"
          value={`${(data.drawdown_from_ath_pct * 100).toFixed(1)}%`}
          subValue="from peak"
          color="red"
          progress={Math.abs(data.drawdown_from_ath_pct * 100)}
          delay={300}
        />
        <MetricCard 
          icon="ArrowUpRight"
          label="Floor Recovery"
          value={`${(data.recovery_from_atl_pct * 100).toFixed(1)}%`}
          subValue="from bottom"
          color="emerald"
          progress={Math.min(100, data.recovery_from_atl_pct * 10)}
          delay={400}
        />
      </div>

      {/* centerpiece Gauge */}
      <div className="mt-4">
        <CycleGauge 
          currentPrice={data.current_price}
          ath={data.ath}
          atl={data.atl}
          positionPercent={data.position_in_range * 100}
          drawdown={data.drawdown_from_ath_pct * 100}
          recovery={data.recovery_from_atl_pct * 100}
          daysSinceAth={data.days_since_ath}
          daysSinceAtl={data.days_since_atl}
        />
      </div>

      {/* Yearly Expansion History */}
      <YearlyTimeline 
        yearly={data.yearly}
        ath={data.ath}
        atl={data.atl}
        selectedYear={selectedYear}
      />

      {/* Governance Footer */}
      <GovernancePanel meta={meta} />
    </div>
  );
};

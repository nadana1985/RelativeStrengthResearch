// No imports needed currently

interface FailurePanelProps {
  metrics: {
    failure_rate: number;
    valid_signal_count: number;
    total_signal_count: number;
    signal_density: number;
  };
}

export const FailurePanel = ({ metrics }: FailurePanelProps) => {
  const getRateColor = (rate: number) => {
    if (rate >= 0.6) return '#ef4444'; // Red
    if (rate >= 0.4) return '#f59e0b'; // Orange
    return '#10b981'; // Green
  };

  const failureRatePercent = (metrics.failure_rate * 100).toFixed(1);

  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '24px', padding: '10px 0' }}>
      <div style={{ display: 'flex', flexDirection: 'column' }}>
        <span style={{ color: '#9ca3af', fontSize: '0.7rem', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '4px' }}>
          Unbiased Failure Rate
        </span>
        <span style={{ fontSize: '32px', fontWeight: 800, color: getRateColor(metrics.failure_rate), lineHeight: 1 }}>
          {failureRatePercent}%
        </span>
      </div>

      <div style={{ display: 'flex', gap: '48px', flexGrow: 1, justifyContent: 'flex-end' }}>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end' }}>
          <span style={{ color: '#9ca3af', fontSize: '0.7rem', marginBottom: '4px' }}>Realized Signals</span>
          <span style={{ fontSize: '1.2rem', fontWeight: 600, color: '#fff' }}>{metrics.valid_signal_count}</span>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end' }}>
          <span style={{ color: '#9ca3af', fontSize: '0.7rem', marginBottom: '4px' }}>Total Signals</span>
          <span style={{ fontSize: '1.2rem', fontWeight: 600, color: '#fff' }}>{metrics.total_signal_count}</span>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end' }}>
          <span style={{ color: '#9ca3af', fontSize: '0.7rem', marginBottom: '4px' }}>Signal Density</span>
          <span style={{ fontSize: '1.2rem', fontWeight: 600, color: '#fff' }}>{(metrics.signal_density * 100).toFixed(1)}%</span>
        </div>
      </div>
    </div>
  );
};

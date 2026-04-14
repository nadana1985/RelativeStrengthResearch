import React from 'react';

export const RegimeBadge: React.FC<{ phase: string }> = ({ phase }) => {
  const getPhaseStyles = () => {
    switch (phase) {
      case 'EARLY': return { backgroundColor: 'var(--regime-blue)', border: '1px solid #3b82f6' };
      case 'MID': return { backgroundColor: 'var(--regime-green)', border: '1px solid #10b981' };
      case 'LATE': return { backgroundColor: 'var(--regime-orange)', border: '1px solid #f59e0b' };
      default: return { backgroundColor: '#444', border: '1px solid #666' };
    }
  };

  return (
    <span className="badge" style={getPhaseStyles()}>
      {phase}
    </span>
  );
};

export const StateTag: React.FC<{ state: string }> = ({ state }) => {
  const getTagStyles = () => {
    switch (state) {
      case 'BULL':
      case 'ACCELERATION':
        return { color: 'var(--rank-bright-green)' };
      case 'RANGE':
        return { color: '#facc15' };
      case 'BEAR':
        return { color: '#ef4444' };
      default:
        return { color: '#9ca3af' };
    }
  };

  return (
    <span className="tag" style={getTagStyles()}>
      {state}
    </span>
  );
};

export const TableSkeleton: React.FC = () => (
  <div className="skeleton-container">
    {[...Array(10)].map((_, i) => (
      <div key={i} className="skeleton-row" style={{ width: '100%', height: '40px', marginBottom: '8px', opacity: 0.1 }} />
    ))}
  </div>
);

import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { AssetTable } from '../components/AssetTable';
import type { AssetSummary } from '../api/l6';

const mockAssets: AssetSummary[] = [
  {
    symbol: 'SOL',
    rank: 1,
    dominance_percentile: 0.99,
    quality_score: 9.5,
    structural_state: 'BULL',
    strength_start_ts: 1711718400000,
    event_age_days: 10,
    regime_phase: 'MID',
  },
  {
    symbol: 'BTC',
    rank: 2,
    dominance_percentile: 0.98,
    quality_score: 8.5,
    structural_state: 'ACCELERATION',
    strength_start_ts: 1711718400000,
    event_age_days: 5,
    regime_phase: 'EARLY',
  },
];

// Mock for TanStack Virtual (which needs container measurements)
vi.mock('@tanstack/react-virtual', () => ({
  useVirtualizer: () => ({
    getTotalSize: () => 100,
    getVirtualItems: () => [
      { key: 0, index: 0, start: 0, size: 48 },
      { key: 1, index: 1, start: 48, size: 48 },
    ],
  }),
}));

describe('AssetTable - Deterministic Rendering', () => {
  it('renders rank-based highlights correctly', () => {
    const { container } = render(<AssetTable assets={mockAssets} />);
    
    // Check if symbols exist
    expect(screen.getByText('SOL')).toBeInTheDocument();
    expect(screen.getByText('BTC')).toBeInTheDocument();

    // Snapshot check for deterministic layout
    expect(container).toMatchSnapshot();
  });
});

import { queryOptions } from '@tanstack/react-query';

const BASE_URL = '/api/v1/l6';

export interface AssetSummary {
  symbol: string;
  rank: number;
  dominance_percentile: number;
  quality_score: number;
  structural_state: string;
  strength_start_ts: number;
  event_age_days: number;
  regime_phase: 'EARLY' | 'MID' | 'LATE' | 'NONE';
}

export interface DayView {
  date: string;
  assets: AssetSummary[];
}

export interface MonthLeader {
  symbol: string;
  rank: number;
  dominance_percentile: number;
}

export interface MonthDay {
  date: string;
  leaders: MonthLeader[];
}

export interface MonthView {
  year: number;
  month: number;
  days: MonthDay[];
}

export interface YearMonth {
  month: number;
  mean_dominance: number;
  top_asset: string;
}

export interface YearView {
  year: number;
  months: YearMonth[];
}

export interface HHPoint {
  timestamp: number;
  rs_value: number;
}

export interface TransitionInfo {
  start_timestamp: number;
  end_timestamp: number | null;
  duration_days: number | null;
  percent_move: number | null;
  status: 'COMPLETED' | 'ONGOING';
  termination_reason: 'NEXT_STATE' | 'LAST_DATA' | null;
}

export interface StructureEvent {
  event_id: string;
  hh: {
    confirmation: HHPoint;
    peak: HHPoint;
  };
  transition: TransitionInfo;
}

export interface StructureEventsView {
  symbol: string;
  events: StructureEvent[];
  meta: {
    l2_hash: string;
    l26_hash: string;
    count: number;
    last_visible_timestamp: number;
  };
}

export interface RSStructureView {
  data: any[];
  meta: any;
}

export interface HeatmapCell {
  timestamp: number;
  date: string;
  state: "HH" | "HL" | "LH" | "LL";
  is_transition: boolean;
  event: string | null;
  ohlc: {
    open: number;
    high: number;
    low: number;
    close: number;
  };
  ctle: {
    delta_t: number | null;
    phase: "EARLY" | "CONFIRMED" | "LATE" | "NONE" | null;
  };
}

export interface MarketExtremesData {
  symbol: string;
  ath: number;
  ath_timestamp: number;
  atl: number;
  atl_timestamp: number;
  current_price: number;
  distance_to_ath_pct: number;
  drawdown_from_ath_pct: number;
  recovery_from_atl_pct: number;
  days_since_ath: number;
  days_since_atl: number;
  position_in_range: number;
  days_ath_to_atl: number;
  days_atl_to_now: number;
  yearly: Record<string, {
    high: number;
    high_ts: number;
    low: number;
    low_ts: number;
  }>;
}

export interface MarketExtremesResponse {
  data: MarketExtremesData;
  meta: {
    symbol: string;
    l28_hash: string;
    system_hash: string;
  };
}

export const l6Api = {
  fetchYear: async (year: number): Promise<YearView> => {
    const res = await fetch(`${BASE_URL}/year/${year}`);
    if (!res.ok) throw new Error('Failed to fetch year data');
    return res.json();
  },
  fetchMonth: async (year: number, month: number): Promise<MonthView> => {
    const res = await fetch(`${BASE_URL}/month/${year}/${month}`);
    if (!res.ok) throw new Error('Failed to fetch month data');
    return res.json();
  },
  fetchDay: async (date: string): Promise<DayView> => {
    const res = await fetch(`${BASE_URL}/day/${date}`);
    if (!res.ok) throw new Error('Failed to fetch day data');
    const data: DayView = await res.json();
    // Enforce UI Sort Guarantee
    data.assets.sort((a, b) => a.rank - b.rank);
    return data;
  },
  fetchRSStructure: async (
    symbol: string,
    l2Hash: string,
    l26Hash: string,
    start?: number,
    end?: number
  ): Promise<RSStructureView> => {
    let url = `${BASE_URL}/asset/rs_structure/${symbol}?l2_hash=${l2Hash}&l26_hash=${l26Hash}`;
    if (start) url += `&start=${start}`;
    if (end) url += `&end=${end}`;

    const res = await fetch(url);
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to fetch RS structure');
    }
    return res.json();
  },
  fetchStructureEvents: async (
    symbol: string,
    l2Hash: string,
    l26Hash: string
  ): Promise<StructureEventsView> => {
    const url = `${BASE_URL}/asset/structure_events/${symbol}?l2_hash=${l2Hash}&l26_hash=${l26Hash}`;
    const res = await fetch(url);
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to fetch structure events');
    }
    return res.json();
  },
  fetchHeatmap: async (symbol: string): Promise<HeatmapResponse> => {
    const res = await fetch(`${BASE_URL}/heatmap/${symbol}`);
    if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Failed to fetch heatmap data');
    }
    return res.json();
  },
  fetchHealth: async (): Promise<any> => {
    const res = await fetch(`${BASE_URL}/health`);
    if (!res.ok) throw new Error('Failed to fetch system health');
    return res.json();
  },
  fetchExtremes: async (symbol: string, l28Hash: string): Promise<MarketExtremesResponse> => {
    const res = await fetch(`${BASE_URL}/asset/extremes/${symbol}?l28_hash=${l28Hash}`);
    if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Failed to fetch extremes');
    }
    return res.json();
  },
};

export const l6Queries = {
  year: (year: number) =>
    queryOptions({
      queryKey: ['l6', 'year', year],
      queryFn: () => l6Api.fetchYear(year),
    }),
  month: (year: number, month: number) =>
    queryOptions({
      queryKey: ['l6', 'month', year, month],
      queryFn: () => l6Api.fetchMonth(year, month),
    }),
  day: (date: string) =>
    queryOptions({
      queryKey: ['l6', 'day', date],
      queryFn: () => l6Api.fetchDay(date),
    }),
  rsStructure: (symbol: string, l2Hash: string, l26Hash: string, start?: number, end?: number) =>
    queryOptions({
      queryKey: ['l6', 'rs_structure', symbol, l2Hash, l26Hash, start, end],
      queryFn: () => l6Api.fetchRSStructure(symbol, l2Hash, l26Hash, start, end),
      enabled: !!symbol && !!l2Hash && !!l26Hash,
    }),
  structureEvents: (symbol: string, l2Hash: string, l26Hash: string) =>
    queryOptions({
      queryKey: ['l6', 'structure_events', symbol, l2Hash, l26Hash],
      queryFn: () => l6Api.fetchStructureEvents(symbol, l2Hash, l26Hash),
      enabled: !!symbol && !!l2Hash && !!l26Hash,
    }),
  heatmap: (symbol: string) =>
    queryOptions({
        queryKey: ['l6', 'heatmap', symbol],
        queryFn: () => l6Api.fetchHeatmap(symbol),
        enabled: !!symbol,
    }),
  health: () =>
    queryOptions({
      queryKey: ['l6', 'health'],
      queryFn: () => l6Api.fetchHealth(),
      staleTime: 1000 * 60 * 60, // 1 hour
    }),
  extremes: (symbol: string, l28Hash: string) =>
    queryOptions({
        queryKey: ['l6', 'extremes', symbol, l28Hash],
        queryFn: () => l6Api.fetchExtremes(symbol, l28Hash),
        enabled: !!symbol && !!l28Hash,
    }),
};


import { useState, useEffect } from 'react';

export interface AlphaData {
  series: SeriesItem[];
  global_metrics: {
    unbiased_failure_rate: number;
    valid_signal_count: number;
    total_signal_count: number;
    signal_density: number;
  };
  governance: {
    symbol: string;
  };
}

export interface SeriesItem {
  ts: number;
  price: {
    o: number;
    h: number;
    l: number;
    c: number;
  };
  authoritative_signal: {
    ctle_flag: boolean;
  };
  validation: {
    alpha_7d: number | null;
    exhaustion_dist: number | null;
    failure_density: number | null;
    realization_ts: number | null;
    signal_equity: number | null;
    signal_ts: number | null;
  };
}

export const useAlphaData = (symbol: string) => {
  const [data, setData] = useState<AlphaData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    fetch(`/data/ui_alpha_${symbol}.json`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        return res.json();
      })
      .then((json) => {
        setData(json);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, [symbol]);

  return { data, loading, error };
};

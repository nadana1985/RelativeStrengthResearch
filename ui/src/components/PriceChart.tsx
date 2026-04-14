import { useEffect, useRef } from 'react';
import { createChart, ColorType, CandlestickSeries, createSeriesMarkers } from 'lightweight-charts';
import type { IChartApi } from 'lightweight-charts';

interface PriceChartProps {
  data: any[];
  signalMarkers: any[];
  outcomeMarkers: any[];
  autoZoom?: boolean;
  activeSignalTs?: number | null;
  fullscreen?: boolean;
}

export const PriceChart = ({ data, signalMarkers, outcomeMarkers, autoZoom, activeSignalTs, fullscreen }: PriceChartProps) => {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);

  useEffect(() => {
    if (!chartContainerRef.current) return;

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: '#0b0f14' },
        textColor: '#d1d5db',
      },
      grid: {
        vertLines: { color: '#1f2937' },
        horzLines: { color: '#1f2937' },
      },
      width: chartContainerRef.current.clientWidth,
      height: chartContainerRef.current.clientHeight,
      timeScale: {
        borderColor: '#374151',
        timeVisible: true,
        secondsVisible: false,
      },
    });

    const candlestickSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#10b981',
      downColor: '#ef4444',
      borderVisible: false,
      wickUpColor: '#10b981',
      wickDownColor: '#ef4444',
    });

    candlestickSeries.setData(data);

    const allMarkers = [...signalMarkers, ...outcomeMarkers]
      .sort((a, b) => a.time - b.time)
      .map(m => ({
        ...m,
        size: m.signal_ts === activeSignalTs ? 2 : (m.shape === 'circle' ? 1 : 1.5),
        color: m.signal_ts === activeSignalTs ? '#f59e0b' : m.color,
      }));

    createSeriesMarkers(candlestickSeries, allMarkers);

    if ((autoZoom || fullscreen) && allMarkers.length > 0) {
      if (fullscreen) {
        chart.timeScale().fitContent();
      } else {
        const first = allMarkers[0].time;
        const last = allMarkers[allMarkers.length - 1].time;
        chart.timeScale().setVisibleRange({ from: first, to: last + 86400 * 7 });
      }
    } else {
      chart.timeScale().fitContent();
    }

    chartRef.current = chart;

    const handleResize = () => {
      if (chartRef.current && chartContainerRef.current) {
        chartRef.current.applyOptions({
          width: chartContainerRef.current.clientWidth,
          height: chartContainerRef.current.clientHeight,
        });
      }
    };

    window.addEventListener('resize', handleResize);

    // Initial force resize for fullscreen transition
    setTimeout(handleResize, 50);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, [data, signalMarkers, outcomeMarkers, autoZoom, activeSignalTs, fullscreen]);

  return <div ref={chartContainerRef} style={{ width: '100%', height: '100%' }} />;
};

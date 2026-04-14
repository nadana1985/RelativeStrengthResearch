import { useMemo, useState, useRef, useCallback, useEffect } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceArea,
  ReferenceLine,
  Brush,
} from 'recharts';
import { format } from 'date-fns';
import type { StructureEvent } from '../api/l6';

interface DataPoint {
  ts: string; // ISO 8601 UTC String
  rs: number;
  state: string;
}

interface RSStructureChartProps {
  data: DataPoint[];
  symbol: string;
  events: StructureEvent[];
  height?: number;
}

const STATE_COLORS: Record<string, string> = {
  HH: '#059669', // Strong Green
  HL: '#a7f3d0', // Light Green (Emerald 200)
  LH: '#f97316', // Orange
  LL: '#dc2626', // Red
  UNDEFINED: '#1f2937', // Deep Slate / Gray
};

const STATE_LABELS: Record<string, string> = {
  HH: 'Higher High',
  HL: 'Higher Low',
  LH: 'Lower High',
  LL: 'Lower Low',
  UNDEFINED: 'Pre-Confirmation',
};

// Internal mapping to convert ISO strings to numbers for Recharts timing
const prepareChartData = (data: DataPoint[]) => {
    return data.map(d => ({
        ...d,
        ts_num: new Date(d.ts).getTime()
    }));
};

const formatUTC = (ts: string | number, formatStr: string) => {
    const date = new Date(ts);
    if (formatStr === 'yyyy-MM-dd') {
        return date.toISOString().split('T')[0];
    }
    if (formatStr === 'MMM d') {
        return date.toLocaleString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' });
    }
    if (formatStr === 'MMM yyyy') {
        return date.toLocaleString('en-US', { month: 'short', year: 'numeric', timeZone: 'UTC' });
    }
    return format(date, formatStr);
};

export const RSStructureChart = ({ data: rawData, symbol, events, height = 400 }: RSStructureChartProps) => {
  // Pre-process data for Recharts (convert ts to number)
  const data = useMemo(() => prepareChartData(rawData), [rawData]);
  // 1. View Window State
  const [viewWindow, setViewWindow] = useState({
    startIndex: Math.max(0, data.length - 180),
    endIndex: data.length - 1
  });

  // Reset window if data changes (new asset)
  useEffect(() => {
    setViewWindow({
      startIndex: Math.max(0, data.length - 180),
      endIndex: data.length - 1
    });
  }, [data.length, symbol]);

  const visibleStartTs = data[viewWindow.startIndex]?.ts || 0;
  const visibleEndTs = data[viewWindow.endIndex]?.ts || Infinity;

  // 2. Process Structural Segments with Clipping
  const structuralSegments = useMemo(() => {
    return events
      .sort((a, b) => a.transition.start_timestamp - b.transition.start_timestamp)
      .map((event, index) => {
        const startTs = event.transition.start_timestamp;
        const endTs = event.transition.end_timestamp || data[data.length - 1]?.ts || Date.now();

        // Visible Range Clipping
        const clippedStart = Math.max(startTs, visibleStartTs);
        const clippedEnd = Math.min(endTs, visibleEndTs);

        if (clippedStart >= clippedEnd) return null;

        return {
          id: event.event_id,
          x1: clippedStart,
          x2: clippedEnd,
          yOffset: index * 0.05, // Slight vertical offset to prevent overlap flicker
          color: STATE_COLORS['HH'],
          event
        };
      })
      .filter((s): s is NonNullable<typeof s> => s !== null);
  }, [events, visibleStartTs, visibleEndTs, data]);

  // 3. Background State Areas (the blocky highlights)
  const stateAreas = useMemo(() => {
    if (data.length === 0) return [];
    
    const result = [];
    let currentArea = {
      state: data[0].state,
      startTs: data[0].ts_num,
      endTs: data[0].ts_num,
    };

    for (let i = 1; i < data.length; i++) {
      if (data[i].state === currentArea.state) {
        currentArea.endTs = data[i].ts_num;
      } else {
        result.push(currentArea);
        currentArea = {
          state: data[i].state,
          startTs: data[i].ts_num,
          endTs: data[i].ts_num,
        };
      }
    }
    result.push(currentArea);
    return result;
  }, [data]);

  // 4. Year Boundaries
  const yearLines = useMemo(() => {
    const lines: { ts: number; year: number }[] = [];
    for (let i = 1; i < data.length; i++) {
        const prevYear = new Date(data[i-1].ts_num).getFullYear();
        const currYear = new Date(data[i].ts_num).getFullYear();
        if (currYear > prevYear) {
            lines.push({ ts: data[i].ts_num, year: currYear });
        }
    }
    return lines;
  }, [data]);

  const isDragging = useRef(false);
  const dragStartX = useRef(0);
  const dragStartWindow = useRef({ start: 0, end: 0 });

  const handleWheel = useCallback((e: React.WheelEvent) => {
    // Only zoom if the Alt key is pressed, otherwise allow page scrolling
    if (!e.altKey) return;

    e.preventDefault();
    const scale = e.deltaY > 0 ? 1.1 : 0.9;
    const currentSize = viewWindow.endIndex - viewWindow.startIndex;
    const newSize = Math.max(10, Math.min(data.length, Math.floor(currentSize * scale)));
    if (newSize === currentSize) return;
    const diff = newSize - currentSize;
    const newStart = Math.max(0, Math.min(data.length - 10, viewWindow.startIndex - Math.floor(diff / 2)));
    const newEnd = Math.min(data.length - 1, newStart + newSize);
    setViewWindow({ startIndex: newStart, endIndex: newEnd });
  }, [viewWindow, data.length]);

  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    isDragging.current = true;
    dragStartX.current = e.clientX;
    dragStartWindow.current = { start: viewWindow.startIndex, end: viewWindow.endIndex };
  }, [viewWindow]);

  const handleMouseMove = useCallback((e: React.MouseEvent) => {
    if (!isDragging.current) return;
    const deltaX = e.clientX - dragStartX.current;
    const chartWidth = 1000; 
    const visiblePoints = viewWindow.endIndex - viewWindow.startIndex;
    const indexDelta = Math.floor((deltaX / chartWidth) * visiblePoints);
    if (indexDelta === 0) return;
    const newStart = Math.max(0, Math.min(data.length - visiblePoints, dragStartWindow.current.start - indexDelta));
    const newEnd = Math.min(data.length - 1, newStart + visiblePoints);
    setViewWindow({ startIndex: newStart, endIndex: newEnd });
  }, [viewWindow, data.length]);

  const handleMouseUp = useCallback(() => {
    isDragging.current = false;
  }, []);

  const currentState = data.length > 0 ? data[data.length - 1].state : 'N/A';

  return (
    <div 
        onWheel={handleWheel}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        style={{ 
            width: '100%', 
            height: height + 100, 
            background: '#0b0f14', 
            padding: '24px', 
            borderRadius: '12px', 
            border: '1px solid #1f2937',
            boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
            cursor: isDragging.current ? 'grabbing' : 'crosshair',
            userSelect: 'none'
        }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <div>
          <h3 style={{ color: '#fff', margin: 0, fontSize: '1.25rem', fontWeight: 600 }}>Structural Truth Explorer (V2)</h3>
          <p style={{ color: '#9ca3af', margin: '4px 0 0 0', fontSize: '0.875rem' }}>
            Asset: {symbol} | {events.length} HH Regimes Detected | 
            <span className="ml-2 text-blue-400 opacity-80">Alt + Scroll to Zoom</span>
          </p>
        </div>
        
        <div style={{ 
            background: `${STATE_COLORS[currentState]}22`,
            color: STATE_COLORS[currentState],
            padding: '6px 14px', 
            borderRadius: '6px', 
            fontSize: '0.75rem', 
            fontWeight: 800,
            border: `1px solid ${STATE_COLORS[currentState]}44`,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'flex-end'
        }}>
          <span style={{ fontSize: '0.65rem', opacity: 0.8, color: '#fff' }}>CURRENT STATE</span>
          {currentState} - {STATE_LABELS[currentState] || 'Unknown'}
        </div>
      </div>
      
      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={data} margin={{ top: 20, right: 30, left: 10, bottom: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />
          
          <XAxis 
            dataKey="ts_num" 
            type="number"
            scale="time"
            domain={['dataMin', 'dataMax']}
            tickFormatter={(ts) => formatUTC(ts, 'MMM d')}
            stroke="#4b5563"
            fontSize={11}
            tick={{ fill: '#9ca3af' }}
            tickMargin={10}
          />
          
          <YAxis 
            yAxisId="rs"
            stroke="#4b5563" 
            fontSize={11} 
            tickFormatter={(val) => {
                if (val === 0) return '0';
                if (Math.abs(val) < 0.0001) return val.toExponential(2);
                return val.toFixed(6);
            }}
            domain={['auto', 'auto']}
            tick={{ fill: '#9ca3af' }}
            axisLine={false}
          />

          {/* Hidden Axis for Indicators (Ribbons) */}
          <YAxis 
            yAxisId="indicator" 
            hide={true} 
            domain={[0, 1]} 
          />
          
          <Tooltip 
            content={({ active, payload, label }) => {
                if (active && payload && payload.length && label !== undefined) {
                    const point = payload.find(p => p.dataKey === 'rs')?.payload as any;
                    if (!point) return null;

                    const event = events.find(e => 
                        point.ts_num >= e.transition.start_timestamp && 
                        (!e.transition.end_timestamp || point.ts_num <= e.transition.end_timestamp)
                    );

                    return (
                        <div style={{ background: '#111827', border: '1px solid #374151', borderRadius: '8px', padding: '12px', color: '#fff' }}>
                            <div style={{ color: '#9ca3af', fontSize: '10px', marginBottom: '4px' }}>{formatUTC(point.ts, 'yyyy-MM-dd')}</div>
                            <div style={{ fontSize: '14px', fontWeight: 'bold' }}>RS: {point.rs.toFixed(8)}</div>
                            <div style={{ color: STATE_COLORS[point.state], fontWeight: 'bold' }}>STATE: {point.state}</div>
                            
                            {event && (
                                <div style={{ marginTop: '8px', borderTop: '1px solid #374151', paddingTop: '8px' }}>
                                    <div style={{ color: '#10b981', fontSize: '11px', fontWeight: 'bold' }}>HH REGIME ACTIVE</div>
                                    <div style={{ fontSize: '10px' }}>Move: {event.transition.percent_move?.toFixed(2)}%</div>
                                    <div style={{ fontSize: '10px' }}>Duration: {event.transition.duration_days} days</div>
                                    <div style={{ fontSize: '10px', color: '#666' }}>ID: {event.event_id.split('-')[0]}</div>
                                </div>
                            )}
                        </div>
                    );
                }
                return null;
            }}
          />
          
          {/* Background State Highlights (Full Height) */}
          {stateAreas.map((area: any, idx: number) => (
            <ReferenceArea 
              key={`area-${idx}`}
              yAxisId="rs"
              x1={area.startTs}
              x2={area.endTs}
              fill={STATE_COLORS[area.state]}
              fillOpacity={0.04}
              stroke="none"
            />
          ))}

          {/* New Deterministic HH Regimes (Ribbon at Top) */}
          {structuralSegments.map((seg: any) => (
            <ReferenceArea
                key={`regime-${seg.id}`}
                yAxisId="indicator"
                x1={seg.x1}
                x2={seg.x2}
                y1={0.96}
                y2={1}
                fill={seg.color}
                fillOpacity={0.25}
                stroke={seg.color}
                strokeOpacity={0.5}
                strokeWidth={1}
            />
          ))}

          {/* HH Confirmation Markers */}
          {events.map((event) => (
              <ReferenceLine
                  key={`marker-${event.event_id}`}
                  yAxisId="rs"
                  x={event.hh.confirmation.timestamp}
                  stroke="#10b981"
                  strokeWidth={2}
                  label={{ 
                      position: 'top', 
                      value: 'HH', 
                      fill: '#10b981', 
                      fontSize: 10,
                      fontWeight: 'bold',
                      offset: 10
                  }}
              />
          ))}
          
          {/* Year Demarcation */}
          {yearLines.map((l, idx) => (
             <ReferenceLine
                key={`year-${idx}`}
                yAxisId="rs"
                x={l.ts}
                stroke="#374151"
                strokeWidth={1}
                label={{ 
                    position: 'bottom', 
                    value: l.year.toString(), 
                    fill: '#4b5563', 
                    fontSize: 10,
                    fontWeight: 'bold',
                    offset: 15
                }}
             />
          ))}

          <Line 
            yAxisId="rs"
            type="linear" 
            dataKey="rs" 
            stroke="#f9fafb" 
            strokeWidth={2} 
            dot={false}
            activeDot={{ r: 4, stroke: '#3b82f6', strokeWidth: 2, fill: '#fff' }}
            isAnimationActive={false}
          />

          <Brush 
            dataKey="ts_num" 
            height={30} 
            stroke="#374151" 
            fill="#0b0f14"
            startIndex={viewWindow.startIndex}
            endIndex={viewWindow.endIndex}
            onChange={(res: any) => res && setViewWindow({ startIndex: res.startIndex, endIndex: res.endIndex })}
            tickFormatter={(ts) => formatUTC(ts, 'MMM yyyy')}
          />
        </LineChart>
      </ResponsiveContainer>

      {/* Legend Footer */}
      <div style={{ display: 'flex', gap: '20px', marginTop: '10px', paddingLeft: '40px' }}>
          {Object.entries(STATE_COLORS).map(([state, color]) => (
              <div key={state} style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <div style={{ width: '10px', height: '10px', borderRadius: '2px', background: color, opacity: 0.6 }} />
                  <span style={{ fontSize: '0.65rem', color: '#9ca3af', fontWeight: 600 }}>{state}</span>
              </div>
          ))}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginLeft: '20px' }}>
              <div style={{ width: '20px', height: '10px', borderRadius: '2px', background: '#10b981', opacity: 0.15, border: '1px solid #10b98144' }} />
              <span style={{ fontSize: '0.65rem', color: '#9ca3af', fontWeight: 600 }}>HH Regime (V2)</span>
          </div>
      </div>
    </div>
  );
};


const STATE_LEGEND = [
  { state: 'HH', color: 'bg-emerald-500', label: 'Higher High', description: 'Strong Uptrend (Trend Continuation)' },
  { state: 'HL', color: 'bg-emerald-300', label: 'Higher Low', description: 'Pullback (Healthy Trend)' },
  { state: 'LH', color: 'bg-orange-400', label: 'Lower High', description: 'Weak Rally (Potential Reversal)' },
  { state: 'LL', color: 'bg-red-500', label: 'Lower Low', description: 'Downtrend (Trend Continuation)' },
];

const INDICATOR_LEGEND = [
  { label: 'Transition', element: <div className="w-2 h-2 rounded-full bg-blue-500" />, description: 'Structural State Change' },
  { label: 'Early Phase', element: <div className="w-4 h-4 rounded-full border-2 border-purple-500" />, description: 'CTLE: Early Regime' },
  { label: 'Confirmed', element: <div className="w-4 h-4 rounded-full border-2 border-blue-500" />, description: 'CTLE: Confirmed Regime' },
  { label: 'Late Phase', element: <div className="w-4 h-4 rounded-full border-2 border-gray-500" />, description: 'CTLE: Late/Extended' },
];

export const Legend = () => {
  return (
    <div className="flex flex-wrap gap-8 p-4 bg-surface/50 border border-white/5 rounded-xl backdrop-blur-md">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-3">
        {STATE_LEGEND.map((item) => (
          <div key={item.state} className="flex items-center gap-3">
            <div className={`w-4 h-4 rounded-sm ${item.color} shadow-sm`} />
            <div className="flex flex-col">
              <span className="text-xs font-bold text-white/90">{item.state} — {item.label}</span>
              <span className="text-[10px] text-white/40 leading-none">{item.description}</span>
            </div>
          </div>
        ))}
      </div>
      
      <div className="w-px bg-white/10 hidden lg:block" />

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-3">
        {INDICATOR_LEGEND.map((item) => (
          <div key={item.label} className="flex items-center gap-3">
            <div className="flex items-center justify-center w-4 h-4">
              {item.element}
            </div>
            <div className="flex flex-col">
              <span className="text-xs font-bold text-white/90">{item.label}</span>
              <span className="text-[10px] text-white/40 leading-none">{item.description}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

import { useState } from 'react';
import {
  useFloating,
  autoUpdate,
  offset,
  flip,
  shift,
  useHover,
  useFocus,
  useDismiss,
  useRole,
  useInteractions,
  FloatingPortal,
} from '@floating-ui/react';
import type { HeatmapCell } from '../../api/l6';

interface TooltipProps {
  cell: HeatmapCell;
  children: React.ReactNode;
}

export const Tooltip = ({ cell, children }: TooltipProps) => {
  const [isOpen, setIsOpen] = useState(false);

  const { refs, floatingStyles, context } = useFloating({
    open: isOpen,
    onOpenChange: setIsOpen,
    middleware: [
      offset(10),
      flip({ fallbackAxisSideDirection: 'start' }),
      shift(),
    ],
    whileElementsMounted: autoUpdate,
  });

  const hover = useHover(context, { move: false });
  const focus = useFocus(context);
  const dismiss = useDismiss(context);
  const role = useRole(context, { role: 'tooltip' });

  const { getReferenceProps, getFloatingProps } = useInteractions([
    hover,
    focus,
    dismiss,
    role,
  ]);

  return (
    <>
      <div ref={refs.setReference} {...getReferenceProps()} className="h-full w-full">
        {children}
      </div>
      {isOpen && (
        <FloatingPortal>
          <div
            ref={refs.setFloating}
            style={floatingStyles}
            {...getFloatingProps()}
            className="z-50 bg-[#0b0f14] border border-white/10 rounded-lg p-3 shadow-2xl backdrop-blur-xl min-w-[200px]"
          >
            <div className="flex flex-col gap-2">
              <div className="flex justify-between items-center border-b border-white/5 pb-2 mb-1">
                <span className="text-[10px] text-white/40 uppercase tracking-wider font-bold">
                  {cell.date}
                </span>
                <span className="badge bg-white/10 text-white/60 text-[9px]">
                  {cell.timestamp}
                </span>
              </div>
              
              <div className="flex flex-col gap-1">
                <div className="flex justify-between items-center">
                  <span className="text-[10px] text-white/40">Structural State</span>
                  <span className={`text-xs font-bold ${
                    cell.state === 'HH' ? 'text-emerald-400' :
                    cell.state === 'HL' ? 'text-emerald-200' :
                    cell.state === 'LH' ? 'text-orange-400' :
                    'text-red-500'
                  }`}>{cell.state}</span>
                </div>
                {cell.event && (
                   <div className="flex justify-between items-center">
                     <span className="text-[10px] text-white/40">Event</span>
                     <span className="text-[10px] font-mono text-emerald-500/80 tracking-tighter truncate max-w-[120px]">
                       {cell.event.split('-')[0]}
                     </span>
                   </div>
                )}
              </div>

              <div className="mt-2 pt-2 border-t border-white/5">
                 <div className="grid grid-cols-2 gap-x-3 gap-y-1">
                    <div className="flex justify-between">
                       <span className="text-[9px] text-white/30">O</span>
                       <span className="text-[10px] text-white/80 font-mono">{cell.ohlc.open.toFixed(6)}</span>
                    </div>
                    <div className="flex justify-between">
                       <span className="text-[9px] text-white/30">H</span>
                       <span className="text-[10px] text-white/80 font-mono">{cell.ohlc.high.toFixed(6)}</span>
                    </div>
                    <div className="flex justify-between">
                       <span className="text-[9px] text-white/30">L</span>
                       <span className="text-[10px] text-white/80 font-mono">{cell.ohlc.low.toFixed(6)}</span>
                    </div>
                    <div className="flex justify-between">
                       <span className="text-[9px] text-white/30">C</span>
                       <span className="text-[10px] text-white/80 font-mono">{cell.ohlc.close.toFixed(6)}</span>
                    </div>
                 </div>
              </div>

              {cell.ctle.phase && (
                <div className="mt-2 pt-2 border-t border-white/5">
                   <div className="flex justify-between items-center px-1">
                      <div className="flex gap-2 items-center">
                         <div className={`w-1.5 h-1.5 rounded-full ${
                           cell.ctle.phase === 'EARLY' ? 'bg-purple-500' :
                           cell.ctle.phase === 'CONFIRMED' ? 'bg-blue-500' :
                           'bg-gray-500'
                         }`} />
                         <span className="text-[10px] font-bold text-white/60">{cell.ctle.phase}</span>
                      </div>
                      <span className="text-[10px] font-mono text-white/40">Age: {cell.ctle.delta_t}d</span>
                   </div>
                </div>
              )}
            </div>
          </div>
        </FloatingPortal>
      )}
    </>
  );
};

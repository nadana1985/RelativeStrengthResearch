import { useNavigate, useParams } from 'react-router-dom';
import { addDays, subDays, format, parseISO, isValid } from 'date-fns';

export const FREEZE_DATE = '2026-04-06';
export const EARLIEST_DATE = '2024-01-01';

export function useL6Navigation() {
  const navigate = useNavigate();
  const params = useParams();

  const selectedYear = params.year ? parseInt(params.year) : 2026;
  const selectedMonth = params.month ? parseInt(params.month) : 4;
  const selectedDate = params.date || FREEZE_DATE;

  const setYear = (year: number) => {
    const cappedYear = Math.min(Math.max(year, 2024), 2026);
    navigate(`/year/${cappedYear}`);
  };

  const setMonth = (year: number, month: number) => {
    const cappedYear = Math.min(Math.max(year, 2024), 2026);
    navigate(`/month/${cappedYear}/${month}`);
  };

  const setDay = (date: string) => {
    let finalDate = date;
    if (date > FREEZE_DATE) finalDate = FREEZE_DATE;
    if (date < EARLIEST_DATE) finalDate = EARLIEST_DATE;
    navigate(`/day/${finalDate}`);
  };

  const stepDay = (delta: number) => {
    const current = parseISO(selectedDate);
    if (!isValid(current)) return;
    
    const next = delta > 0 ? addDays(current, delta) : subDays(current, Math.abs(delta));
    setDay(format(next, 'yyyy-MM-dd'));
  };

  const jumpToNextActive = (direction: 'prev' | 'next') => {
    // In this governed system, active dates correspond to weekly audit points (7-day intervals)
    stepDay(direction === 'next' ? 7 : -7);
  };

  return {
    selectedYear,
    selectedMonth,
    selectedDate,
    setYear,
    setMonth,
    setDay,
    stepDay,
    jumpToNextActive,
  };
}

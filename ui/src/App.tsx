import { BrowserRouter, Routes, Route, Navigate, Link, useParams } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { YearView } from './views/YearView';
import { MonthView } from './views/MonthView';
import { DayView } from './views/DayView';
import { HeatmapView } from './components/heatmap/Heatmap';
import { GovernanceShield } from './components/GovernanceShield';
import './index.css';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutes
      retry: (failureCount, error: any) => {
        if (error?.status === 403) return false;
        return failureCount < 2;
      },
    },
  },
});

function HeatmapViewWrapper() {
  const { symbol } = useParams<{ symbol: string }>();
  return <HeatmapView symbol={symbol || 'ETHUSDT'} />;
}

function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="app-shell">
      <header className="nav-header">
        <Link to="/" style={{ textDecoration: 'none', color: 'inherit' }}>
          <h1>L6 Determinstic Replay</h1>
        </Link>
        <nav style={{ display: 'flex', gap: '24px' }}>
          <Link to="/year/2026" style={{ textDecoration: 'none', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Year</Link>
          <Link to="/month/2026/4" style={{ textDecoration: 'none', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Month</Link>
          <Link to="/day/2026-04-06" style={{ textDecoration: 'none', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Day</Link>
          <Link to="/heatmap/ETHUSDT" style={{ textDecoration: 'none', color: '#3b82f6', fontSize: '0.9rem', fontWeight: 'bold' }}>Heatmap</Link>
        </nav>
      </header>
      <main className="main-content">
        {children}
      </main>
      <GovernanceShield />
    </div>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AppShell>
          <Routes>
            <Route path="/" element={<Navigate to="/day/2026-04-06" replace />} />
            <Route path="/year/:year" element={<YearView />} />
            <Route path="/month/:year/:month" element={<MonthView />} />
            <Route path="/day/:date" element={<DayView />} />
            <Route path="/heatmap/:symbol" element={<HeatmapViewWrapper />} />
          </Routes>
        </AppShell>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

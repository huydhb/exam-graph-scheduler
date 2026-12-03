import { lazy, Suspense } from 'react';
import { Link, Route, Routes } from 'react-router-dom';
import AppShell from '../components/layout/AppShell';
import { ActiveDatasetProvider } from '../components/layout/ActiveDatasetContext';
import BenchmarkPage from '../features/benchmark/BenchmarkPage';
import DashboardPage from '../features/dashboard/DashboardPage';
import DatasetsPage from '../features/datasets/DatasetsPage';
import ExamSettingsPage from '../features/exam-settings/ExamSettingsPage';
import HelpPage from '../features/help/HelpPage';
import PracticePage from '../features/practice/PracticePage';
import TimetablePage from '../features/timetable/TimetablePage';

const GraphPage = lazy(() => import('../features/graph/GraphPage'));

export default function App() {
  return <ActiveDatasetProvider>
    <Suspense fallback={<p role="status" className="p-8 text-sm text-ink-muted">Đang tải trang…</p>}>
      <Routes>
        <Route element={<AppShell />}>
          <Route index element={<DashboardPage />} />
          <Route path="datasets" element={<DatasetsPage />} />
          <Route path="settings" element={<ExamSettingsPage />} />
          <Route path="graph" element={<div className="legacy-page"><GraphPage /></div>} />
          <Route path="practice" element={<PracticePage />} />
          <Route path="benchmark" element={<BenchmarkPage />} />
          <Route path="timetable" element={<TimetablePage />} />
          <Route path="help" element={<HelpPage />} />
          <Route path="*" element={<section className="rounded-panel border border-line bg-white p-6">
            <h1 className="mb-2 text-xl font-semibold">Không tìm thấy trang</h1>
            <Link className="text-sm font-semibold text-primary-strong" to="/">Về trang Tổng quan</Link>
          </section>} />
        </Route>
      </Routes>
    </Suspense>
  </ActiveDatasetProvider>;
}

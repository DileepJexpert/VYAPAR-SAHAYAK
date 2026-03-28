import { Routes, Route, Navigate, Outlet } from 'react-router-dom';
import { useAuth } from './hooks/useAuth';
import { Loader2 } from 'lucide-react';
import React, { lazy, Suspense, ReactNode } from 'react';

/* ---------- Lazy-loaded pages ---------- */
const LoginPage = lazy(() => import('./pages/Login'));
const DashboardPage = lazy(() => import('./pages/Dashboard'));
const BusinessesPage = lazy(() => import('./pages/Businesses'));
const BusinessDetailPage = lazy(() => import('./pages/BusinessDetail'));
const MessagesPage = lazy(() => import('./pages/Messages'));
const LLMMetricsPage = lazy(() => import('./pages/LLMMetrics'));
const RevenuePage = lazy(() => import('./pages/Revenue'));
const SystemPage = lazy(() => import('./pages/System'));

/* ---------- Loading fallback ---------- */
function PageLoader() {
  return (
    <div className="flex h-screen items-center justify-center">
      <Loader2 className="h-8 w-8 animate-spin text-indigo-600" />
    </div>
  );
}

/* ---------- Protected route wrapper ---------- */
function ProtectedRoute({ children }: { children?: ReactNode }) {
  const { isAuthenticated } = useAuth();
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return <>{children ?? <Outlet />}</>;
}

/* ---------- Public route wrapper (redirect if already logged in) ---------- */
function PublicRoute({ children }: { children: ReactNode }) {
  const { isAuthenticated } = useAuth();
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }
  return <>{children}</>;
}

/* ---------- App ---------- */
export default function App() {
  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        {/* Public */}
        <Route
          path="/login"
          element={
            <PublicRoute>
              <LoginPage />
            </PublicRoute>
          }
        />

        {/* Protected */}
        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/businesses" element={<BusinessesPage />} />
          <Route path="/businesses/:id" element={<BusinessDetailPage />} />
          <Route path="/messages" element={<MessagesPage />} />
          <Route path="/llm-metrics" element={<LLMMetricsPage />} />
          <Route path="/revenue" element={<RevenuePage />} />
          <Route path="/system" element={<SystemPage />} />
        </Route>

        {/* Catch-all */}
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </Suspense>
  );
}

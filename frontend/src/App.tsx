import { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { Sidebar, NavTab } from './components/Sidebar';
import { OverviewView } from './components/OverviewView';
import { IncidentsView } from './components/IncidentsView';
import { IncidentDetailView } from './components/IncidentDetailView';
import { MetricsLogsView } from './components/MetricsLogsView';
import { AlertsView } from './components/AlertsView';
import { DatasetUploadView } from './components/DatasetUploadView';
import { ReportsView } from './components/ReportsView';
import { LoginView } from './components/LoginView';
import { AnalyzeModal } from './components/AnalyzeModal';
import { api, DashboardSummary, Incident, Alert, UserProfile } from './services/api';
import { AlertCircle, RefreshCw } from 'lucide-react';

export default function App() {
  const [currentUser, setCurrentUser] = useState<UserProfile | null>(() => api.getCurrentUser());
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(() => !!api.getCurrentUser());
  const [currentTab, setCurrentTab] = useState<NavTab>('overview');
  
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);
  const [selectedReportId, setSelectedReportId] = useState<string | null>(null);
  
  const [isBackendConnected, setIsBackendConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [fetchError, setFetchError] = useState<string | null>(null);
  const [isSimulatorOpen, setIsSimulatorOpen] = useState(false);

  useEffect(() => {
    if (isAuthenticated) {
      verifyAndFetch();

      // Periodic live health check every 10 seconds
      const interval = setInterval(() => {
        checkHealth();
      }, 10000);

      return () => clearInterval(interval);
    }
  }, [isAuthenticated]);

  const verifyAndFetch = async () => {
    try {
      const verifiedUser = await api.getMe();
      setCurrentUser(verifiedUser);
      await fetchInitialData();
    } catch {
      setCurrentUser(null);
      setIsAuthenticated(false);
      setIsLoading(false);
    }
  };

  const checkHealth = async () => {
    try {
      const health = await api.getHealth();
      if (health && health.status === 'healthy') {
        setIsBackendConnected(true);
      } else {
        setIsBackendConnected(false);
      }
    } catch {
      setIsBackendConnected(false);
    }
  };

  const fetchInitialData = async () => {
    setIsLoading(true);
    setFetchError(null);
    try {
      await checkHealth();

      const [sum, incs, alts] = await Promise.all([
        api.getDashboardSummary(),
        api.getIncidents(100),
        api.getAlerts(),
      ]);

      setSummary(sum);
      setIncidents(incs.items);
      setAlerts(alts.items);

      if (incs.items.length > 0) {
        setSelectedIncident(incs.items[0]);
        setSelectedReportId(incs.items[0].incident_id);
      }
      setIsBackendConnected(true);
    } catch (e: any) {
      console.warn('Backend currently unreachable; operating with mock fallbacks:', e);
      setIsBackendConnected(false);
      setFetchError(e.message || 'Unable to connect to FastAPI backend on http://127.0.0.1:8000.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleLoginSuccess = (user: UserProfile) => {
    setCurrentUser(user);
    setIsAuthenticated(true);
    setCurrentTab('overview');
  };

  const handleLogout = async () => {
    await api.logout();
    setCurrentUser(null);
    setIsAuthenticated(false);
  };

  const handleSelectIncident = (inc: Incident) => {
    setSelectedIncident(inc);
    setSelectedReportId(inc.incident_id);
    setCurrentTab('detail');
  };

  const handleOpenReport = (incId: string) => {
    setSelectedReportId(incId);
    setCurrentTab('reports');
  };

  const handleAnalysisComplete = (newIncident: Incident) => {
    setIncidents((prev) => [newIncident, ...prev]);
    setSelectedIncident(newIncident);
    setSelectedReportId(newIncident.incident_id);
    api.getDashboardSummary()
      .then((sum) => setSummary(sum))
      .catch((err) => console.warn('Could not refresh summary:', err));
  };

  // Section 5: Show login page first, no landing page
  if (!isAuthenticated) {
    return <LoginView onLoginSuccess={handleLoginSuccess} />;
  }

  const activeAlertCount = alerts.filter((a) => a.status === 'active').length;

  return (
    <div className="flex flex-col h-screen overflow-hidden bg-[#0b0f19] text-slate-100">
      {/* Top Navigation */}
      <Navbar
        activeAlerts={activeAlertCount}
        isBackendConnected={isBackendConnected}
        currentUser={currentUser}
        onLogout={handleLogout}
        onNavigateToAlerts={() => setCurrentTab('alerts')}
        onOpenSimulator={() => setIsSimulatorOpen(true)}
      />

      {/* Disconnected Top Warning Banner */}
      {!isBackendConnected && (
        <div className="bg-amber-500/10 border-b border-amber-500/20 text-amber-300 px-6 py-1.5 text-xs flex items-center justify-between shrink-0">
          <div className="flex items-center space-x-2">
            <AlertCircle className="w-4 h-4 text-amber-400 shrink-0" />
            <span>
              <strong>Backend Disconnected:</strong> Could not reach FastAPI at http://127.0.0.1:8000. Telemetry displayed is cached demo data.
            </span>
          </div>
          <button
            onClick={fetchInitialData}
            className="flex items-center space-x-1.5 bg-amber-500/20 hover:bg-amber-500/30 text-amber-200 px-2 py-0.5 rounded text-[11px] font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className="w-3 h-3" />
            <span>Retry Connection</span>
          </button>
        </div>
      )}

      {/* Main Workspace with Fixed Sidebar and Independent Scroll */}
      <div className="flex flex-1 overflow-hidden">
        {/* Fixed Sidebar */}
        <Sidebar
          currentTab={currentTab}
          onSelectTab={setCurrentTab}
          activeAlertCount={activeAlertCount}
        />

        {/* Independent Scrolling Main Content Area */}
        <main className="flex-1 overflow-y-auto p-6 bg-[#0b0f19]">
          <div className="max-w-7xl mx-auto">
            {isLoading ? (
              <div className="flex flex-col items-center justify-center h-96 space-y-3">
                <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin" />
                <p className="text-xs text-slate-400 font-medium">Synchronizing portal telemetry...</p>
              </div>
            ) : fetchError && !summary ? (
              <div className="bg-[#0f172a] border border-rose-500/30 rounded-xl p-8 text-center max-w-lg mx-auto my-12 space-y-3">
                <AlertCircle className="w-10 h-10 text-rose-400 mx-auto" />
                <h3 className="text-sm font-bold text-white">Connection Error</h3>
                <p className="text-xs text-slate-400">{fetchError}</p>
                <button
                  onClick={fetchInitialData}
                  className="mt-3 bg-cyan-600 hover:bg-cyan-500 text-white text-xs px-4 py-2 rounded-lg font-medium transition-colors cursor-pointer"
                >
                  Retry Connection
                </button>
              </div>
            ) : (
              <>
                {currentTab === 'overview' && (
                  <OverviewView
                    summary={summary}
                    recentIncidents={incidents}
                    onSelectIncident={handleSelectIncident}
                    onNavigateToTab={(tab) => setCurrentTab(tab as NavTab)}
                  />
                )}

                {currentTab === 'incidents' && (
                  <IncidentsView
                    incidents={incidents}
                    onSelectIncident={handleSelectIncident}
                    onOpenReport={handleOpenReport}
                  />
                )}

                {currentTab === 'detail' && (
                  <IncidentDetailView
                    incident={selectedIncident}
                    allIncidents={incidents}
                    onSelectIncident={setSelectedIncident}
                    onBack={() => setCurrentTab('incidents')}
                    onOpenReport={handleOpenReport}
                    onAnalysisComplete={handleAnalysisComplete}
                  />
                )}

                {currentTab === 'metrics_logs' && <MetricsLogsView />}

                {currentTab === 'alerts' && (
                  <AlertsView alerts={alerts} onRefreshAlerts={fetchInitialData} />
                )}

                {currentTab === 'datasets' && <DatasetUploadView />}

                {currentTab === 'reports' && (
                  <ReportsView
                    currentIncidentId={selectedReportId}
                    allIncidents={incidents}
                    onSelectIncidentId={setSelectedReportId}
                  />
                )}
              </>
            )}
          </div>
        </main>
      </div>

      <AnalyzeModal
        isOpen={isSimulatorOpen}
        onClose={() => setIsSimulatorOpen(false)}
        onAnalysisComplete={handleAnalysisComplete}
      />
    </div>
  );
}

export { App };

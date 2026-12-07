import React from 'react';
import {
  Activity,
  AlertTriangle,
  Clock,
  Cpu,
  Database,
  ChevronRight,
  TrendingUp,
  BarChart2,
  ArrowUpRight,
  Layers
} from 'lucide-react';
import { DashboardSummary, Incident } from '../services/api';

interface OverviewViewProps {
  summary: DashboardSummary | null;
  recentIncidents: Incident[];
  onSelectIncident: (inc: Incident) => void;
  onNavigateToTab: (tab: string) => void;
}

export const OverviewView: React.FC<OverviewViewProps> = ({
  summary,
  recentIncidents,
  onSelectIncident,
  onNavigateToTab,
}) => {
  if (!summary) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="flex flex-col items-center space-y-3">
          <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin" />
          <p className="text-slate-400 text-xs font-medium">Aggregating portal telemetry streams...</p>
        </div>
      </div>
    );
  }

  // Prioritized 6 KPI Cards according to Phase 1 specification:
  // 1. Monitored incidents
  // 2. Critical and warning alerts
  // 3. Average response time
  // 4. CPU and memory utilization
  // 5. Database and network latency
  // 6. Error count & SLA breaches
  const kpis = [
    {
      label: 'Monitored Incidents',
      value: summary.total_monitored_incidents,
      sub: `${summary.anomalous_events_count} anomalous events detected`,
      icon: Activity,
      color: 'text-cyan-400',
      bg: 'bg-cyan-500/10 border-cyan-500/20',
      isDanger: false,
    },
    {
      label: 'Critical & Warning Alerts',
      value: `${summary.active_alerts_count}`,
      sub: `${summary.critical_alerts_count} critical, ${summary.warning_alerts_count} warning`,
      icon: AlertTriangle,
      color: summary.critical_alerts_count > 0 ? 'text-rose-400' : summary.warning_alerts_count > 0 ? 'text-amber-400' : 'text-emerald-400',
      bg: summary.critical_alerts_count > 0 ? 'bg-rose-500/10 border-rose-500/20' : 'bg-slate-800/80 border-slate-700/60',
      isDanger: summary.active_alerts_count > 0,
    },
    {
      label: 'Avg Response Time',
      value: `${summary.avg_response_time_ms} ms`,
      sub: summary.avg_response_time_ms > 500 ? 'Exceeds SLA threshold (>500ms)' : 'Within normal SLA (<500ms)',
      icon: Clock,
      color: summary.avg_response_time_ms > 500 ? 'text-rose-400' : 'text-emerald-400',
      bg: summary.avg_response_time_ms > 500 ? 'bg-rose-500/10 border-rose-500/20' : 'bg-emerald-500/10 border-emerald-500/20',
      isDanger: summary.avg_response_time_ms > 500,
    },
    {
      label: 'CPU & Memory Utilization',
      value: `${summary.avg_cpu_usage_pct}% / ${summary.avg_memory_usage_pct}%`,
      sub: `CPU ${summary.avg_cpu_usage_pct}% • RAM ${summary.avg_memory_usage_pct}%`,
      icon: Cpu,
      color: summary.avg_cpu_usage_pct > 80 || summary.avg_memory_usage_pct > 85 ? 'text-amber-400' : 'text-blue-400',
      bg: summary.avg_cpu_usage_pct > 80 ? 'bg-amber-500/10 border-amber-500/20' : 'bg-blue-500/10 border-blue-500/20',
      isDanger: summary.avg_cpu_usage_pct > 80,
    },
    {
      label: 'DB & Network Latency',
      value: `${summary.avg_db_query_time_ms}ms / ${summary.avg_network_latency_ms}ms`,
      sub: `DB query: ${summary.avg_db_query_time_ms}ms • Net: ${summary.avg_network_latency_ms}ms`,
      icon: Database,
      color: summary.avg_db_query_time_ms > 400 || summary.avg_network_latency_ms > 150 ? 'text-purple-400' : 'text-slate-300',
      bg: 'bg-purple-500/10 border-purple-500/20',
      isDanger: summary.avg_db_query_time_ms > 400,
    },
    {
      label: 'Total HTTP Errors',
      value: `${summary.total_errors}`,
      sub: summary.total_errors > 10 ? 'Elevated 5xx exception rate' : 'Normal error budget',
      icon: Layers,
      color: summary.total_errors > 10 ? 'text-rose-400' : 'text-slate-300',
      bg: summary.total_errors > 10 ? 'bg-rose-500/10 border-rose-500/20' : 'bg-slate-800/80 border-slate-700/60',
      isDanger: summary.total_errors > 10,
    },
  ];

  // SVG Trend Chart Data Calculation
  const trendPoints = summary.recent_trend || [];
  const maxResp = Math.max(...trendPoints.map((p) => p.response_time_ms), 1200);
  const chartHeight = 150;
  const chartWidth = 600;

  return (
    <div className="space-y-6">
      {/* Page Title & Status Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Exam Portal Operational Overview</h2>
          <p className="text-xs text-slate-400">
            Real-time telemetry, anomaly detection, and ML root-cause distribution across exam cluster nodes.
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => onNavigateToTab('metrics_logs')}
            className="flex items-center space-x-1.5 text-xs text-slate-300 hover:text-white bg-slate-900 border border-slate-800 hover:border-slate-700 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
            <span>Open Metrics Explorer</span>
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3.5">
        {kpis.map((kpi, idx) => {
          const Icon = kpi.icon;
          return (
            <div
              key={idx}
              className="bg-[#0f172a] border border-slate-800/80 rounded-xl p-3.5 hover:border-slate-700 transition-all flex flex-col justify-between shadow-sm"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-[11px] font-medium text-slate-400">{kpi.label}</span>
                <div className={`p-1.5 rounded-lg border ${kpi.bg}`}>
                  <Icon className={`w-3.5 h-3.5 ${kpi.color}`} />
                </div>
              </div>
              <div>
                <div className="text-lg font-bold text-white tracking-tight font-mono">{kpi.value}</div>
                <div className={`text-[10px] mt-1 truncate ${kpi.isDanger ? 'text-amber-400 font-medium' : 'text-slate-400'}`}>
                  {kpi.sub}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Charts Section: Response Trends & Root Cause Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Trend Area Chart (2 Cols) */}
        <div className="lg:col-span-2 bg-[#0f172a] border border-slate-800 rounded-xl p-5 shadow-sm">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 mb-4">
            <div>
              <h3 className="text-sm font-semibold text-slate-100 flex items-center space-x-2">
                <TrendingUp className="w-4 h-4 text-cyan-400" />
                <span>Response Time & Database Latency Trends</span>
              </h3>
              <p className="text-xs text-slate-400">Chronological telemetry across recent incident intervals</p>
            </div>
            <div className="flex items-center space-x-4 text-xs font-medium">
              <div className="flex items-center space-x-1.5">
                <span className="w-2.5 h-2.5 rounded-sm bg-cyan-400" />
                <span className="text-slate-300">Response Time (ms)</span>
              </div>
              <div className="flex items-center space-x-1.5">
                <span className="w-2.5 h-2.5 rounded-sm bg-purple-400" />
                <span className="text-slate-300">DB Query (ms)</span>
              </div>
            </div>
          </div>

          {/* SVG Chart with Axis Markers */}
          <div className="w-full overflow-x-auto relative pt-2">
            <svg viewBox={`0 0 ${chartWidth} ${chartHeight}`} className="w-full h-40">
              <defs>
                <linearGradient id="cyanGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#06b6d4" stopOpacity="0.35" />
                  <stop offset="100%" stopColor="#06b6d4" stopOpacity="0.0" />
                </linearGradient>
              </defs>

              {/* Horizontal Reference Grid Lines */}
              <line x1="0" y1="25" x2={chartWidth} y2="25" stroke="#1e293b" strokeDasharray="3 3" />
              <line x1="0" y1="75" x2={chartWidth} y2="75" stroke="#1e293b" strokeDasharray="3 3" />
              <line x1="0" y1="125" x2={chartWidth} y2="125" stroke="#1e293b" strokeDasharray="3 3" />

              {/* Y-axis Labels */}
              <text x="5" y="20" fill="#64748b" fontSize="9" fontFamily="monospace">
                ~{Math.round(maxResp)}ms
              </text>
              <text x="5" y="70" fill="#64748b" fontSize="9" fontFamily="monospace">
                ~{Math.round(maxResp / 2)}ms
              </text>
              <text x="5" y="120" fill="#64748b" fontSize="9" fontFamily="monospace">
                SLA Threshold: 500ms
              </text>

              {/* Polyline & Area */}
              {trendPoints.length > 1 && (
                <>
                  <polygon
                    points={`0,${chartHeight} ${trendPoints
                      .map((p, i) => `${(i / (trendPoints.length - 1)) * chartWidth},${chartHeight - (p.response_time_ms / maxResp) * (chartHeight - 35)}`)
                      .join(' ')} ${chartWidth},${chartHeight}`}
                    fill="url(#cyanGrad)"
                  />
                  <polyline
                    points={trendPoints
                      .map((p, i) => `${(i / (trendPoints.length - 1)) * chartWidth},${chartHeight - (p.response_time_ms / maxResp) * (chartHeight - 35)}`)
                      .join(' ')}
                    fill="none"
                    stroke="#06b6d4"
                    strokeWidth="2.2"
                  />
                  {/* DB Latency Polyline */}
                  <polyline
                    points={trendPoints
                      .map((p, i) => `${(i / (trendPoints.length - 1)) * chartWidth},${chartHeight - (p.db_query_time_ms / maxResp) * (chartHeight - 35)}`)
                      .join(' ')}
                    fill="none"
                    stroke="#a855f7"
                    strokeWidth="1.8"
                    strokeDasharray="4 2"
                  />
                </>
              )}
            </svg>
          </div>
          <div className="flex justify-between text-[10px] text-slate-500 mt-2 font-mono">
            <span>T - 40 Intervals</span>
            <span>Historical Midpoint</span>
            <span>Live Telemetry Head</span>
          </div>
        </div>

        {/* Root-Cause Distribution Card (1 Col) */}
        <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5 flex flex-col justify-between shadow-sm">
          <div>
            <h3 className="text-sm font-semibold text-slate-100 flex items-center space-x-2 mb-1">
              <BarChart2 className="w-4 h-4 text-cyan-400" />
              <span>Root-Cause Distribution</span>
            </h3>
            <p className="text-xs text-slate-400 mb-4">ML multi-class classification breakdown</p>

            <div className="space-y-3">
              {Object.entries(summary.root_cause_distribution).map(([cause, count]) => {
                const total = summary.total_monitored_incidents || 1;
                const pct = Math.round((count / total) * 100);
                const colorMap: Record<string, string> = {
                  database_bottleneck: 'bg-purple-500',
                  cpu_overload: 'bg-amber-500',
                  memory_pressure: 'bg-blue-500',
                  network_congestion: 'bg-indigo-500',
                  application_failure: 'bg-rose-500',
                  normal: 'bg-emerald-500',
                };
                const barColor = colorMap[cause] || 'bg-slate-500';

                return (
                  <div key={cause} className="text-xs">
                    <div className="flex justify-between text-slate-300 font-medium mb-1">
                      <span className="capitalize">{cause.replace('_', ' ')}</span>
                      <span className="text-slate-400 font-mono">
                        {count} ({pct}%)
                      </span>
                    </div>
                    <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
                      <div className={`h-full ${barColor} rounded-full transition-all duration-500`} style={{ width: `${Math.min(100, Math.max(3, pct))}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800 text-[11px] text-slate-400 flex justify-between items-center">
            <span>Model: Random Forest (150 trees)</span>
            <button
              onClick={() => onNavigateToTab('detail')}
              className="text-cyan-400 hover:text-cyan-300 font-medium cursor-pointer"
            >
              Inspect Diagnosis →
            </button>
          </div>
        </div>
      </div>

      {/* Recent Incidents Table */}
      <div className="bg-[#0f172a] border border-slate-800 rounded-xl overflow-hidden shadow-sm">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-100">Recent Incident Telemetry</h3>
            <p className="text-xs text-slate-400">Classified examination slowdowns with telemetry evidence</p>
          </div>
          <button
            onClick={() => onNavigateToTab('incidents')}
            className="text-xs text-cyan-400 hover:text-cyan-300 font-medium flex items-center space-x-1 cursor-pointer"
          >
            <span>View All ({summary.total_monitored_incidents})</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/60 text-slate-400 uppercase text-[10px] font-semibold tracking-wider border-b border-slate-800">
              <tr>
                <th className="py-2.5 px-4">Incident ID</th>
                <th className="py-2.5 px-4">Timestamp</th>
                <th className="py-2.5 px-4">Severity</th>
                <th className="py-2.5 px-4">Predicted Root Cause</th>
                <th className="py-2.5 px-4">Confidence</th>
                <th className="py-2.5 px-4">Key Evidence Metric</th>
                <th className="py-2.5 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-medium">
              {recentIncidents.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-500 text-xs">
                    No recent incidents logged. System operating normally.
                  </td>
                </tr>
              ) : (
                recentIncidents.slice(0, 6).map((inc) => {
                  const isCrit = inc.severity === 'critical';
                  const isWarn = inc.severity === 'warning';
                  const sevBadge = isCrit
                    ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                    : isWarn
                    ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                    : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';

                  const topEvidence = inc.evidence && inc.evidence.length > 0 ? inc.evidence[0] : null;

                  return (
                    <tr key={inc.incident_id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-4 font-mono text-cyan-400 font-semibold">{inc.incident_id}</td>
                      <td className="py-3 px-4 text-slate-400">
                        {inc.timestamp.replace('T', ' ').slice(0, 19)}
                      </td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider border ${sevBadge}`}>
                          {inc.severity}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-slate-200 capitalize font-medium">
                        {inc.predicted_root_cause.replace('_', ' ')}
                      </td>
                      <td className="py-3 px-4 text-slate-300 font-mono">
                        {inc.confidence ? `${(inc.confidence * 100).toFixed(1)}%` : 'Rule-based'}
                      </td>
                      <td className="py-3 px-4 text-slate-400 truncate max-w-xs">
                        {topEvidence ? (
                          <span className="text-slate-300">
                            {topEvidence.metric}: <b className="text-cyan-400">{topEvidence.observed_value}</b>
                          </span>
                        ) : (
                          <span className="text-slate-500">Nominal baseline</span>
                        )}
                      </td>
                      <td className="py-3 px-4 text-right">
                        <button
                          onClick={() => onSelectIncident(inc)}
                          className="text-xs bg-slate-800 hover:bg-cyan-600 hover:text-white text-slate-300 px-2.5 py-1 rounded transition-colors inline-flex items-center space-x-1 cursor-pointer"
                        >
                          <span>Deep Dive</span>
                          <ArrowUpRight className="w-3 h-3" />
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

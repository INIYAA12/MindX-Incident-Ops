import React, { useState } from 'react';
import { CheckCircle2, AlertTriangle, Check } from 'lucide-react';
import { Alert, api } from '../services/api';

interface AlertsViewProps {
  alerts: Alert[];
  onRefreshAlerts: () => void;
}

export const AlertsView: React.FC<AlertsViewProps> = ({ alerts, onRefreshAlerts }) => {
  const [filterStatus, setFilterStatus] = useState<'all' | 'active' | 'acknowledged' | 'resolved'>('active');
  const [updatingId, setUpdatingId] = useState<string | null>(null);

  const handleUpdate = async (alertId: string, status: 'acknowledged' | 'resolved') => {
    setUpdatingId(alertId);
    try {
      await api.updateAlertStatus(alertId, status);
      onRefreshAlerts();
    } catch (e) {
      console.error('Failed to update alert:', e);
    } finally {
      setUpdatingId(null);
    }
  };

  const filtered = alerts.filter((a) => {
    if (filterStatus === 'all') return true;
    return a.status === filterStatus;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white tracking-tight">Alert Center</h2>
        <p className="text-xs text-slate-400">
          Monitor threshold breaches, operational anomalies, and update alert remediation lifecycles.
        </p>
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center space-x-2 border-b border-slate-800 pb-3 text-xs">
        {[
          { id: 'active', label: 'Active Alerts' },
          { id: 'acknowledged', label: 'Acknowledged' },
          { id: 'resolved', label: 'Resolved' },
          { id: 'all', label: 'All History' },
        ].map((tab) => {
          const isActive = filterStatus === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setFilterStatus(tab.id as any)}
              className={`px-3 py-1.5 rounded-lg font-medium transition-colors ${
                isActive
                  ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/20'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* Alert List Cards */}
      <div className="space-y-3">
        {filtered.length === 0 ? (
          <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-12 text-center text-slate-500 text-xs">
            <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto mb-2 opacity-80" />
            <p>No alerts in the '{filterStatus}' category. All monitored thresholds are nominal.</p>
          </div>
        ) : (
          filtered.map((alert) => {
            const isCrit = alert.severity === 'critical';
            const badgeColor = isCrit
              ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
              : 'bg-amber-500/10 text-amber-400 border-amber-500/20';

            return (
              <div
                key={alert.alert_id}
                className="bg-[#0f172a] border border-slate-800 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 hover:border-slate-700 transition-all shadow-md"
              >
                <div className="flex items-start space-x-3.5">
                  <div className={`p-2 rounded-xl border mt-0.5 shrink-0 ${badgeColor}`}>
                    <AlertTriangle className="w-4 h-4" />
                  </div>
                  <div>
                    <div className="flex items-center space-x-2.5 mb-1">
                      <span className="font-semibold text-sm text-white">{alert.title}</span>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase tracking-wider border ${badgeColor}`}>
                        {alert.severity}
                      </span>
                      <span className="text-[10px] font-mono bg-slate-800 text-slate-400 px-2 py-0.5 rounded">
                        Status: {alert.status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-300 leading-relaxed max-w-2xl">{alert.message}</p>
                    <div className="text-[11px] text-slate-500 mt-1 font-mono">
                      Alert ID: {alert.alert_id} • Triggered: {alert.timestamp.replace('T', ' ')}
                    </div>
                  </div>
                </div>

                {/* Status action buttons */}
                <div className="flex items-center space-x-2 shrink-0 self-end sm:self-center">
                  {alert.status === 'active' && (
                    <button
                      disabled={updatingId === alert.alert_id}
                      onClick={() => handleUpdate(alert.alert_id, 'acknowledged')}
                      className="text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-1.5 rounded-lg border border-slate-700 transition-colors"
                    >
                      Acknowledge
                    </button>
                  )}
                  {alert.status !== 'resolved' && (
                    <button
                      disabled={updatingId === alert.alert_id}
                      onClick={() => handleUpdate(alert.alert_id, 'resolved')}
                      className="text-xs bg-emerald-600 hover:bg-emerald-500 text-white font-medium px-3 py-1.5 rounded-lg shadow-sm shadow-emerald-600/20 transition-all flex items-center space-x-1"
                    >
                      <Check className="w-3.5 h-3.5" />
                      <span>Resolve</span>
                    </button>
                  )}
                  {alert.status === 'resolved' && (
                    <span className="text-xs text-emerald-400 flex items-center space-x-1 font-medium bg-emerald-500/10 border border-emerald-500/20 px-3 py-1 rounded-lg">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Resolved</span>
                    </span>
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};

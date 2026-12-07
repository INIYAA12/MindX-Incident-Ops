import React, { useState } from 'react';
import {
  ArrowLeft,
  AlertOctagon,
  CheckCircle2,
  AlertTriangle,
  FileText,
  ShieldAlert,
  Cpu,
  Sparkles,
  HelpCircle,
  Activity
} from 'lucide-react';
import { Incident, api } from '../services/api';
import { SIMULATED_PRESETS } from '../data/presets';

interface IncidentDetailViewProps {
  incident: Incident | null;
  allIncidents?: Incident[];
  onSelectIncident?: (inc: Incident) => void;
  onBack: () => void;
  onOpenReport: (incId: string) => void;
  onAnalysisComplete?: (newIncident: Incident) => void;
}

export const IncidentDetailView: React.FC<IncidentDetailViewProps> = ({
  incident,
  allIncidents = [],
  onSelectIncident,
  onBack,
  onOpenReport,
  onAnalysisComplete,
}) => {
  const [isSimulating, setIsSimulating] = useState(false);
  const [selectedPresetKey, setSelectedPresetKey] = useState<string>('');

  if (!incident) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <AlertOctagon className="w-12 h-12 text-slate-600" />
        <p className="text-slate-400 text-sm">Select an incident from the Explorer to inspect root-cause diagnosis.</p>
        <button
          onClick={onBack}
          className="text-xs bg-slate-800 hover:bg-slate-700 text-cyan-400 px-4 py-2 rounded-lg transition-colors cursor-pointer"
        >
          Return to Incident List
        </button>
      </div>
    );
  }

  const m = incident.metrics || ({} as any);
  const isCrit = incident.severity === 'critical';
  const isWarn = incident.severity === 'warning';
  const sevColor = isCrit
    ? 'text-rose-400 border-rose-500/20 bg-rose-500/10'
    : isWarn
    ? 'text-amber-400 border-amber-500/20 bg-amber-500/10'
    : 'text-emerald-400 border-emerald-500/20 bg-emerald-500/10';

  const formatVal = (val: any, suffix = '') => {
    if (val === undefined || val === null || isNaN(val)) return 'Unavailable';
    return `${val}${suffix}`;
  };

  const metricsList = [
    {
      label: 'HTTP Response Time',
      val: formatVal(m.response_time_ms, ' ms'),
      threshold: '500 ms',
      pct: m.response_time_ms ? Math.min(100, (m.response_time_ms / 2000) * 100) : 0,
      alert: m.response_time_ms > 500,
    },
    {
      label: 'Host CPU Usage',
      val: formatVal(m.cpu_usage_pct, '%'),
      threshold: '85 %',
      pct: m.cpu_usage_pct || 0,
      alert: m.cpu_usage_pct > 85,
    },
    {
      label: 'Host Memory Usage',
      val: formatVal(m.memory_usage_pct, '%'),
      threshold: '85 %',
      pct: m.memory_usage_pct || 0,
      alert: m.memory_usage_pct > 85,
    },
    {
      label: 'DB Query Latency',
      val: formatVal(m.db_query_time_ms, ' ms'),
      threshold: '400 ms',
      pct: m.db_query_time_ms ? Math.min(100, (m.db_query_time_ms / 1500) * 100) : 0,
      alert: m.db_query_time_ms > 400,
    },
    {
      label: 'Client Network Latency',
      val: formatVal(m.network_latency_ms, ' ms'),
      threshold: '150 ms',
      pct: m.network_latency_ms ? Math.min(100, (m.network_latency_ms / 500) * 100) : 0,
      alert: m.network_latency_ms > 150,
    },
    {
      label: 'Gateway Bandwidth Usage',
      val: formatVal(m.bandwidth_usage_pct, '%'),
      threshold: '85 %',
      pct: m.bandwidth_usage_pct || 0,
      alert: m.bandwidth_usage_pct > 85,
    },
    {
      label: 'HTTP 5xx Error Count',
      val: formatVal(m.error_count, ' errors'),
      threshold: '8 errors',
      pct: m.error_count ? Math.min(100, (m.error_count / 50) * 100) : 0,
      alert: m.error_count > 8,
    },
    {
      label: 'Active Candidates',
      val: formatVal(m.active_users, ' users'),
      threshold: 'Baseline SLA',
      pct: m.active_users ? Math.min(100, (m.active_users / 600) * 100) : 0,
      alert: false,
    },
  ];

  const handleRunPresetSimulation = async (presetKey: string) => {
    const preset = SIMULATED_PRESETS[presetKey];
    if (!preset) return;

    setSelectedPresetKey(presetKey);
    setIsSimulating(true);

    try {
      const payload = {
        metrics: {
          ...preset.metrics,
          student_complaint: preset.complaint || undefined,
        },
      };

      const result = await api.analyzeMetrics(payload);
      if (onAnalysisComplete) {
        onAnalysisComplete(result);
      }
      if (onSelectIncident) {
        onSelectIncident(result);
      }
    } catch (err) {
      console.error('Simulation error:', err);
    } finally {
      setIsSimulating(false);
    }
  };

  const isSimulatedIncident = incident.data_provenance?.toLowerCase().includes('scenario') ||
    incident.data_provenance?.toLowerCase().includes('user_submitted');

  return (
    <div className="space-y-6">
      {/* Top Header & Navigation Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div className="flex items-center space-x-3">
          <button
            onClick={onBack}
            className="flex items-center space-x-1.5 text-xs font-medium text-slate-400 hover:text-white bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Incident List</span>
          </button>

          {allIncidents.length > 0 && onSelectIncident && (
            <select
              value={incident.incident_id}
              onChange={(e) => {
                const found = allIncidents.find((i) => i.incident_id === e.target.value);
                if (found) onSelectIncident(found);
              }}
              className="bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-300 font-mono focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              {allIncidents.slice(0, 30).map((inc) => (
                <option key={inc.incident_id} value={inc.incident_id}>
                  {inc.incident_id} ({inc.predicted_root_cause.replace('_', ' ')})
                </option>
              ))}
            </select>
          )}
        </div>

        <button
          onClick={() => onOpenReport(incident.incident_id)}
          className="flex items-center space-x-2 text-xs font-semibold bg-cyan-600 hover:bg-cyan-500 text-white px-4 py-2 rounded-lg shadow-sm shadow-cyan-600/20 transition-all cursor-pointer"
        >
          <FileText className="w-4 h-4 text-cyan-200" />
          <span>Open AI Incident Post-Mortem</span>
        </button>
      </div>

      {/* Simulated Scenario Notice if applicable */}
      {isSimulatedIncident && (
        <div className="bg-cyan-500/10 border border-cyan-500/30 text-cyan-300 px-4 py-2.5 rounded-xl text-xs flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Sparkles className="w-4 h-4 text-cyan-400 shrink-0" />
            <span>
              <strong>Simulated Test Scenario:</strong> Telemetry reflects an offline evaluation scenario executed against the machine learning pipeline.
            </span>
          </div>
          <span className="text-[10px] uppercase font-mono font-bold bg-cyan-500/20 px-2 py-0.5 rounded">
            Simulated
          </span>
        </div>
      )}

      {/* Incident Header Card */}
      <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5 sm:p-6 shadow-xl">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4 pb-5 border-b border-slate-800">
          <div>
            <div className="flex items-center space-x-3 mb-1">
              <h2 className="text-xl sm:text-2xl font-bold text-white font-mono tracking-tight">{incident.incident_id}</h2>
              <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wider border ${sevColor}`}>
                {incident.severity}
              </span>
              <span className="text-xs bg-slate-800 text-slate-300 px-2 py-0.5 rounded-md font-mono">
                Status: {incident.status}
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Timestamp: {incident.timestamp.replace('T', ' ').slice(0, 19)} • Source: {incident.analysis_source} ({incident.data_provenance})
            </p>
          </div>

          <div className="flex items-center space-x-6 text-right">
            <div>
              <div className="text-[11px] text-slate-400">Anomaly Score</div>
              <div className="text-lg font-bold font-mono text-cyan-400">
                {(incident.anomaly_score * 100).toFixed(1)} / 100
              </div>
            </div>
            <div>
              <div className="text-[11px] text-slate-400">ML Calibrated Confidence</div>
              <div className="text-lg font-bold font-mono text-white">
                {incident.confidence ? `${(incident.confidence * 100).toFixed(1)}%` : 'Rule Grounded'}
              </div>
            </div>
          </div>
        </div>

        {/* Primary Diagnosed Root Cause Banner */}
        <div className="mt-5 bg-gradient-to-r from-slate-900 to-[#111c38] border border-cyan-500/30 rounded-xl p-5">
          <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-3">
            <div>
              <div className="text-xs font-semibold uppercase tracking-wider text-cyan-400 mb-1 flex items-center space-x-2">
                <Sparkles className="w-3.5 h-3.5" />
                <span>Primary Diagnosed Root Cause (Hypothesis)</span>
              </div>
              <h3 className="text-xl font-bold text-white capitalize tracking-tight">
                {incident.predicted_root_cause.replace(/_/g, ' ')}
              </h3>
              <p className="text-xs text-slate-300 mt-1 max-w-2xl leading-relaxed">
                The machine learning classifier combined with telemetry threshold rules identified{' '}
                <b className="text-white">{incident.predicted_root_cause.replace(/_/g, ' ')}</b> as the primary bottleneck impairing student exam submission and page navigation.
              </p>
            </div>

            {incident.is_uncertain && (
              <div className="bg-amber-500/10 border border-amber-500/30 px-3 py-2 rounded-lg text-right max-w-xs shrink-0">
                <div className="flex items-center justify-end space-x-1 text-amber-400 text-xs font-semibold">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  <span>Ambiguity Detected</span>
                </div>
                <p className="text-[11px] text-slate-300 mt-0.5">
                  Top prediction margin is narrow. Review alternative hypotheses below.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Grid: Supporting Evidence & Telemetry Gauges */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Supporting Evidence Cards */}
        <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5 space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-white flex items-center space-x-2 mb-1">
              <ShieldAlert className="w-4 h-4 text-cyan-400" />
              <span>Telemetry Evidence & Empirical Deviations</span>
            </h3>
            <p className="text-xs text-slate-400">
              Directly observed anomalies and threshold deviations supporting the model hypothesis.
            </p>
          </div>

          <div className="space-y-2.5">
            {incident.evidence && incident.evidence.length > 0 ? (
              incident.evidence.map((ev, i) => (
                <div
                  key={i}
                  className="bg-slate-900/80 border border-slate-800 rounded-lg p-3 flex flex-col justify-between space-y-1"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-cyan-400 font-mono capitalize">
                      {ev.metric.replace(/_/g, ' ')}
                    </span>
                    <span className="text-[11px] font-mono text-slate-300 bg-slate-800 px-2 py-0.5 rounded">
                      Observed: <b className="text-white">{ev.observed_value}</b>{' '}
                      {ev.threshold ? `(Threshold: ${ev.threshold})` : ''}
                    </span>
                  </div>
                  <p className="text-xs text-slate-300 leading-relaxed">{ev.explanation}</p>
                </div>
              ))
            ) : (
              <div className="p-4 text-center text-xs text-slate-500">
                No critical metric deviations recorded. System operating within SLA limits.
              </div>
            )}
          </div>

          {/* Student Complaint Card */}
          {incident.student_complaint && (
            <div className="p-3.5 rounded-xl bg-amber-500/5 border border-amber-500/20">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-semibold text-amber-400 flex items-center space-x-1.5">
                  <HelpCircle className="w-3.5 h-3.5" />
                  <span>Correlated Student Feedback Ticket</span>
                </span>
                <span className="text-[10px] text-amber-300/60 font-mono">PII Scrubbed</span>
              </div>
              <blockquote className="text-xs text-slate-200 italic leading-relaxed">
                "{incident.student_complaint}"
              </blockquote>
            </div>
          )}

          {/* Alternative Hypotheses */}
          {incident.alternative_causes && incident.alternative_causes.length > 0 && (
            <div className="pt-2 border-t border-slate-800">
              <div className="text-xs font-semibold text-slate-300 mb-2">Alternative Plausible Causes:</div>
              <div className="space-y-1.5">
                {incident.alternative_causes.map((alt, i) => (
                  <div key={i} className="flex items-center justify-between bg-slate-900/60 px-3 py-1.5 rounded-lg text-xs">
                    <span className="capitalize text-slate-300">{(alt.hypothesis || alt.cause || '').replace(/_/g, ' ')}</span>
                    <span className="font-mono text-slate-400">
                      Probability Overlap: <b className="text-cyan-400">{(alt.confidence * 100).toFixed(1)}%</b>
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Observed Metrics vs SLA Thresholds */}
        <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5 space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-white flex items-center space-x-2 mb-1">
              <Cpu className="w-4 h-4 text-cyan-400" />
              <span>Observed Cluster Telemetry vs. SLA Thresholds</span>
            </h3>
            <p className="text-xs text-slate-400">
              Normalized metric bars highlighting deviations from configured SLAs.
            </p>
          </div>

          <div className="space-y-3">
            {metricsList.map((item, idx) => (
              <div key={idx} className="text-xs">
                <div className="flex justify-between text-slate-300 mb-1">
                  <span className="font-medium">{item.label}</span>
                  <div className="space-x-2 font-mono text-[11px]">
                    <span className={item.alert ? 'text-rose-400 font-bold' : 'text-slate-200 font-bold'}>
                      {item.val}
                    </span>
                    <span className="text-slate-500">({item.threshold})</span>
                  </div>
                </div>
                <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-500 ${
                      item.alert ? 'bg-rose-500' : 'bg-cyan-500'
                    }`}
                    style={{ width: `${item.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recommended Immediate Mitigation Actions */}
      <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5 shadow-lg">
        <h3 className="text-sm font-semibold text-white flex items-center space-x-2 mb-1">
          <CheckCircle2 className="w-4 h-4 text-emerald-400" />
          <span>Recommended Engineering Mitigation Roadmap</span>
        </h3>
        <p className="text-xs text-slate-400 mb-4">
          Initial containment steps based on empirical telemetry for {incident.predicted_root_cause.replace(/_/g, ' ')}.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {incident.recommended_actions.map((act, i) => (
            <div key={i} className="bg-slate-900/90 border border-slate-800 p-3 rounded-lg flex items-start space-x-3">
              <span className="w-5 h-5 rounded-full bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold shrink-0 mt-0.5">
                {i + 1}
              </span>
              <p className="text-xs text-slate-200 leading-relaxed">{act}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Test Scenario Presets (Diagnostic Workflow) */}
      <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5">
        <div className="flex items-center justify-between mb-3">
          <div>
            <h3 className="text-sm font-semibold text-white flex items-center space-x-2">
              <Activity className="w-4 h-4 text-cyan-400" />
              <span>Simulate Incident Scenario (Pipeline Verification)</span>
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Select an operational scenario preset to test ML inference and evidence generation in real-time.
            </p>
          </div>
          <span className="text-[10px] text-cyan-300 font-mono bg-cyan-950/60 border border-cyan-500/30 px-2 py-0.5 rounded">
            Diagnostic Test Bench
          </span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2 pt-2">
          {Object.entries(SIMULATED_PRESETS).map(([key, preset]) => (
            <button
              key={key}
              onClick={() => handleRunPresetSimulation(key)}
              disabled={isSimulating}
              className={`p-2.5 rounded-lg border text-left transition-all text-xs cursor-pointer ${
                selectedPresetKey === key
                  ? 'bg-cyan-500/15 border-cyan-500/40 text-cyan-300'
                  : 'bg-slate-900/70 border-slate-800 text-slate-300 hover:border-slate-700 hover:text-white'
              }`}
            >
              <div className="font-semibold truncate">{preset.label}</div>
              <div className="text-[10px] text-slate-500 font-mono mt-0.5 truncate">
                {preset.cause}
              </div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

import React, { useState } from 'react';
import { X, Play, Sparkles, AlertTriangle } from 'lucide-react';
import { api, MetricInput, Incident } from '../services/api';
import { SIMULATED_PRESETS } from '../data/presets';

interface AnalyzeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onAnalysisComplete: (newIncident: Incident) => void;
}

export const AnalyzeModal: React.FC<AnalyzeModalProps> = ({
  isOpen,
  onClose,
  onAnalysisComplete,
}) => {
  const [metrics, setMetrics] = useState<MetricInput>(SIMULATED_PRESETS.db.metrics);
  const [complaint, setComplaint] = useState<string>(SIMULATED_PRESETS.db.complaint);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [result, setResult] = useState<Incident | null>(null);

  if (!isOpen) return null;

  const applyPreset = (key: string) => {
    const p = SIMULATED_PRESETS[key];
    if (p) {
      setMetrics(p.metrics);
      setComplaint(p.complaint);
      setErrorMsg(null);
      setResult(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setErrorMsg(null);
    try {
      const res = await api.analyzeMetrics({
        timestamp: new Date().toISOString(),
        metrics: {
          ...metrics,
          student_complaint: complaint || undefined,
        },
      });
      setResult(res);
      onAnalysisComplete(res);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to run live analysis.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm overflow-y-auto">
      <div className="bg-[#0f172a] border border-slate-800 rounded-2xl w-full max-w-2xl shadow-2xl overflow-hidden my-8">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-white flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-cyan-400" />
              <span>Simulate Incident & Run ML Root-Cause Analysis</span>
            </h3>
            <p className="text-xs text-slate-400">
              Select an exam scenario preset or adjust telemetry parameters to evaluate ML predictions in real-time.
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-5">
          {/* Preset Buttons */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-2">Scenario Presets:</label>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {Object.entries(SIMULATED_PRESETS).map(([key, val]) => (
                <button
                  type="button"
                  key={key}
                  onClick={() => applyPreset(key)}
                  className="px-3 py-2 text-xs font-medium bg-slate-900 border border-slate-800 hover:border-cyan-500 hover:text-cyan-400 text-slate-300 rounded-lg text-left transition-all"
                >
                  {val.label}
                </button>
              ))}
            </div>
          </div>

          {/* Metric Inputs Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div>
              <label className="text-slate-400 block mb-1">Response Time (ms)</label>
              <input
                type="number"
                value={metrics.response_time_ms}
                onChange={(e) => setMetrics({ ...metrics, response_time_ms: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">CPU Usage (%)</label>
              <input
                type="number"
                max={100}
                value={metrics.cpu_usage_pct}
                onChange={(e) => setMetrics({ ...metrics, cpu_usage_pct: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">DB Query Time (ms)</label>
              <input
                type="number"
                value={metrics.db_query_time_ms}
                onChange={(e) => setMetrics({ ...metrics, db_query_time_ms: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Error Count</label>
              <input
                type="number"
                value={metrics.error_count}
                onChange={(e) => setMetrics({ ...metrics, error_count: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Memory Usage (%)</label>
              <input
                type="number"
                max={100}
                value={metrics.memory_usage_pct}
                onChange={(e) => setMetrics({ ...metrics, memory_usage_pct: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Network Latency (ms)</label>
              <input
                type="number"
                value={metrics.network_latency_ms}
                onChange={(e) => setMetrics({ ...metrics, network_latency_ms: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Bandwidth Usage (%)</label>
              <input
                type="number"
                max={100}
                value={metrics.bandwidth_usage_pct}
                onChange={(e) => setMetrics({ ...metrics, bandwidth_usage_pct: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Active Students</label>
              <input
                type="number"
                value={metrics.active_users}
                onChange={(e) => setMetrics({ ...metrics, active_users: Number(e.target.value) })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>
          </div>

          {/* Student Complaint Text */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1">Simulated Student Complaint:</label>
            <input
              type="text"
              value={complaint}
              onChange={(e) => setComplaint(e.target.value)}
              placeholder="e.g. Received 504 Gateway error while submitting answer..."
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
            />
          </div>

          {/* Error Card */}
          {errorMsg && (
            <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{errorMsg}</span>
            </div>
          )}

          {/* Inference Result Card */}
          {result && (
            <div className="bg-gradient-to-r from-slate-900 to-[#121c38] border border-cyan-500/40 rounded-xl p-4 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
                  Diagnosis Result:
                </span>
                <span className="text-xs font-bold font-mono text-white">
                  Confidence: {result.confidence ? `${(result.confidence * 100).toFixed(1)}%` : 'Rule-grounded'}
                </span>
              </div>
              <div className="text-lg font-bold text-white capitalize">
                {result.predicted_root_cause.replace('_', ' ')}
              </div>
              <div className="text-xs text-slate-300">
                Primary Evidence: {result.evidence[0]?.explanation || 'Nominal telemetry baseline.'}
              </div>
            </div>
          )}

          {/* Buttons */}
          <div className="pt-2 flex items-center justify-end space-x-3">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-xs text-slate-400 hover:text-white"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs px-5 py-2 rounded-lg transition-colors flex items-center space-x-2 shadow-md shadow-cyan-600/20"
            >
              {isSubmitting ? (
                <>
                  <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Evaluating Pipeline...</span>
                </>
              ) : (
                <>
                  <Play className="w-3.5 h-3.5" />
                  <span>Execute ML Inference</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

import React, { useState, useEffect } from 'react';
import {
  Printer,
  Download,
  Sparkles,
  RefreshCw,
  CheckCircle2,
  AlertTriangle,
  Copy,
  Check,
  Terminal,
  CheckSquare,
  Square,
  AlertOctagon
} from 'lucide-react';
import { api, IncidentReport, Incident, ChecklistItem } from '../services/api';

interface ReportsViewProps {
  currentIncidentId: string | null;
  allIncidents: Incident[];
  onSelectIncidentId: (id: string) => void;
}

export const ReportsView: React.FC<ReportsViewProps> = ({
  currentIncidentId,
  allIncidents,
  onSelectIncidentId,
}) => {
  const [report, setReport] = useState<IncidentReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [activeId, setActiveId] = useState<string>(currentIncidentId || (allIncidents[0]?.incident_id ?? ''));
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);
  const [toastMessage, setToastMessage] = useState<{ text: string; type: 'success' | 'error' } | null>(null);
  
  // Status & Checklist local state for responsiveness
  const [currentStatus, setCurrentStatus] = useState<string>('Investigating');
  const [checklist, setChecklist] = useState<ChecklistItem[]>([]);
  const [isResolveModalOpen, setIsResolveModalOpen] = useState(false);

  useEffect(() => {
    if (currentIncidentId && currentIncidentId !== activeId) {
      setActiveId(currentIncidentId);
    }
  }, [currentIncidentId]);

  useEffect(() => {
    if (activeId) {
      loadReport(activeId);
    }
  }, [activeId]);

  const showToast = (text: string, type: 'success' | 'error' = 'success') => {
    setToastMessage({ text, type });
    setTimeout(() => {
      setToastMessage(null);
    }, 4000);
  };

  const loadReport = async (incId: string) => {
    setLoading(true);
    try {
      const data = await api.getReport(incId);
      setReport(data);
      setCurrentStatus(data.status || 'Investigating');
      setChecklist(data.resolution_checklist || []);
    } catch (e: any) {
      console.error('Failed to load incident report:', e);
      showToast(e.message || 'Failed to load report from server', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerate = async () => {
    if (!activeId) return;
    setLoading(true);
    try {
      const data = await api.regenerateReport(activeId);
      setReport(data);
      setCurrentStatus(data.status || 'Investigating');
      setChecklist(data.resolution_checklist || []);
      showToast('Incident report re-synthesized successfully.');
    } catch (e: any) {
      console.error('Failed to regenerate report:', e);
      showToast(e.message || 'Report regeneration failed.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    if (!activeId) return;
    setDownloadingPdf(true);
    try {
      const blob = await api.downloadReportPdf(activeId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `MindX_Incident_Report_${activeId}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      showToast(`Downloaded MindX_Incident_Report_${activeId}.pdf`);
    } catch (err: any) {
      console.error('PDF export error:', err);
      showToast(err.message || 'Failed to generate PDF document.', 'error');
    } finally {
      setDownloadingPdf(false);
    }
  };

  const handleCopyCommand = (cmd: string, index: number) => {
    navigator.clipboard.writeText(cmd);
    setCopiedIndex(index);
    showToast('Command copied to clipboard');
    setTimeout(() => setCopiedIndex(null), 2500);
  };

  const handleToggleChecklist = async (itemId: string) => {
    const updated = checklist.map((item) => {
      if (item.id === itemId) {
        return {
          ...item,
          is_completed: !item.is_completed,
          completed_at: !item.is_completed ? new Date().toISOString() : null,
        };
      }
      return item;
    });

    setChecklist(updated);
    try {
      await api.updateIncidentChecklist(activeId, updated);
      showToast('Resolution checklist saved.');
    } catch (err: any) {
      setChecklist(checklist);
      showToast(err.message || 'Could not persist checklist change.', 'error');
    }
  };

  const handleStatusChangeRequest = (newStatus: string) => {
    if (newStatus.toLowerCase() === 'resolved') {
      setIsResolveModalOpen(true);
    } else {
      applyStatusChange(newStatus);
    }
  };

  const applyStatusChange = async (newStatus: string) => {
    try {
      await api.updateIncidentStatus(activeId, newStatus);
      setCurrentStatus(newStatus);
      setIsResolveModalOpen(false);
      showToast(`Incident marked as ${newStatus}.`);
    } catch (err: any) {
      showToast(err.message || 'Status update failed', 'error');
    }
  };

  const completedChecklistCount = checklist.filter((c) => c.is_completed).length;

  return (
    <div className="space-y-6">
      {/* Toast Notification */}
      {toastMessage && (
        <div
          className={`fixed bottom-6 right-6 z-50 px-4 py-3 rounded-xl border shadow-xl text-xs flex items-center space-x-2 transition-all ${
            toastMessage.type === 'success'
              ? 'bg-slate-900 border-cyan-500/40 text-cyan-300'
              : 'bg-rose-950/90 border-rose-500/40 text-rose-300'
          }`}
        >
          {toastMessage.type === 'success' ? (
            <CheckCircle2 className="w-4 h-4 text-cyan-400" />
          ) : (
            <AlertTriangle className="w-4 h-4 text-rose-400" />
          )}
          <span className="font-medium">{toastMessage.text}</span>
        </div>
      )}

      {/* Action Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">AI Incident Post-Mortem & Remediation</h2>
          <p className="text-xs text-slate-400">
            Evidence-grounded root-cause post-mortems with numbered troubleshooting playbooks and verification criteria.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {/* Incident Selector */}
          <select
            value={activeId}
            onChange={(e) => {
              setActiveId(e.target.value);
              onSelectIncidentId(e.target.value);
            }}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-mono cursor-pointer"
          >
            {allIncidents.slice(0, 40).map((inc) => (
              <option key={inc.incident_id} value={inc.incident_id}>
                {inc.incident_id} ({inc.predicted_root_cause.replace('_', ' ')})
              </option>
            ))}
          </select>

          {/* Regenerate Button */}
          <button
            onClick={handleRegenerate}
            disabled={loading}
            className="flex items-center space-x-1.5 text-xs bg-slate-900 hover:bg-slate-800 text-slate-200 px-3 py-1.5 rounded-lg border border-slate-700/80 transition-colors cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin text-cyan-400' : ''}`} />
            <span>Regenerate</span>
          </button>

          {/* Download PDF Button */}
          <button
            onClick={handleDownloadPdf}
            disabled={downloadingPdf || loading}
            className="flex items-center space-x-1.5 text-xs bg-cyan-600 hover:bg-cyan-500 text-white font-medium px-3.5 py-1.5 rounded-lg shadow-sm shadow-cyan-600/20 transition-all cursor-pointer"
          >
            {downloadingPdf ? (
              <>
                <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Exporting PDF...</span>
              </>
            ) : (
              <>
                <Download className="w-3.5 h-3.5" />
                <span>Download PDF</span>
              </>
            )}
          </button>

          {/* Print Report Button */}
          <button
            onClick={() => window.print()}
            className="flex items-center space-x-1.5 text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-1.5 rounded-lg border border-slate-700 transition-colors cursor-pointer"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>Print Report</span>
          </button>
        </div>
      </div>

      {loading ? (
        <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-16 text-center space-y-3">
          <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-xs text-slate-400 font-medium">Generating evidence-grounded incident remediation plan...</p>
        </div>
      ) : !report ? (
        <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-12 text-center text-slate-500 text-xs">
          Select an incident to view its generated report.
        </div>
      ) : (
        <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-6 sm:p-8 shadow-2xl space-y-7 print:bg-white print:text-black print:border-none print:shadow-none">
          {/* Document Header & Incident Status Bar */}
          <div className="border-b border-slate-800 pb-5 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <div className="flex items-center space-x-2 text-cyan-400 text-xs font-semibold uppercase tracking-wider mb-1">
                <Sparkles className="w-3.5 h-3.5" />
                <span>Operational SRE Incident Post-Mortem</span>
              </div>
              <h1 className="text-2xl font-bold text-white tracking-tight">
                Root-Cause Post-Mortem: {report.incident_id}
              </h1>
              <p className="text-xs text-slate-400 mt-1">
                Engine: <span className="text-cyan-300 font-mono">{report.ai_engine}</span> • Generated: {report.generated_at.replace('T', ' ').slice(0, 19)}
              </p>
            </div>

            {/* Resolution Status Dropdown & Checklist Progress */}
            <div className="flex items-center space-x-3">
              <div className="text-right">
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Incident State</div>
                <select
                  value={currentStatus.toLowerCase()}
                  onChange={(e) => handleStatusChangeRequest(e.target.value)}
                  className={`mt-1 font-semibold text-xs rounded-lg px-2.5 py-1 border focus:outline-none cursor-pointer ${
                    currentStatus.toLowerCase() === 'resolved'
                      ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                      : currentStatus.toLowerCase() === 'mitigated'
                      ? 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30'
                      : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                  }`}
                >
                  <option value="open">Open</option>
                  <option value="investigating">Investigating</option>
                  <option value="mitigated">Mitigated</option>
                  <option value="resolved">Resolved</option>
                </select>
              </div>

              <div className="text-right pl-3 border-l border-slate-800">
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Checklist</div>
                <div className="text-xs font-mono font-semibold text-white mt-1">
                  {completedChecklistCount} / {checklist.length} Done
                </div>
              </div>
            </div>
          </div>

          {/* 1. Problem Identified */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">1</span>
              <span>Problem Identified</span>
            </h3>
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 text-xs text-slate-200 leading-relaxed">
              {report.problem_identified || report.executive_summary}
            </div>
          </div>

          {/* 2. Evidence (Telemetry + Apache Logs) */}
          <div className="space-y-3">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">2</span>
              <span>Observed Telemetry & Server Log Evidence</span>
            </h3>

            {/* Telemetry Table */}
            <div className="border border-slate-800 rounded-xl overflow-hidden">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-900 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-800">
                  <tr>
                    <th className="py-2.5 px-4">Metric</th>
                    <th className="py-2.5 px-4">Observed Value</th>
                    <th className="py-2.5 px-4">Threshold</th>
                    <th className="py-2.5 px-4">Technical Explanation</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-medium">
                  {report.evidence && report.evidence.length > 0 ? (
                    report.evidence.map((ev, i) => (
                      <tr key={i} className="hover:bg-slate-800/20">
                        <td className="py-2.5 px-4 font-mono text-cyan-400">{ev.metric}</td>
                        <td className="py-2.5 px-4 text-white font-mono">{ev.observed_value}</td>
                        <td className="py-2.5 px-4 text-slate-400 font-mono">{ev.threshold || 'N/A'}</td>
                        <td className="py-2.5 px-4 text-slate-300">{ev.explanation}</td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={4} className="py-4 text-center text-slate-500 text-xs">
                        All metric values remained inside nominal operational parameters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            {/* Relevant Apache Logs */}
            {report.log_evidence && report.log_evidence.length > 0 && (
              <div className="mt-2 bg-slate-900/60 border border-slate-800 rounded-xl p-3.5 space-y-2">
                <div className="text-[11px] font-semibold text-slate-300 flex items-center space-x-1.5">
                  <Terminal className="w-3.5 h-3.5 text-cyan-400" />
                  <span>Correlated Apache Access Log Evidence:</span>
                </div>
                <div className="space-y-1.5 font-mono text-[11px]">
                  {report.log_evidence.map((l, i) => (
                    <div key={i} className="flex items-center space-x-3 text-slate-300 bg-slate-950/60 px-2.5 py-1 rounded border border-slate-800/60">
                      <span className="text-slate-500">{l.timestamp_iso.slice(-8)}</span>
                      <span className="text-cyan-400 font-semibold">{l.http_method}</span>
                      <span className="text-slate-200">{l.endpoint}</span>
                      <span className={l.status_code >= 400 ? 'text-rose-400 font-bold' : 'text-emerald-400'}>
                        {l.status_code}
                      </span>
                      <span className="text-slate-400">{l.response_time_ms}ms</span>
                      <span className="text-slate-500 text-[10px]">{l.client_ip}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* 3. Likely Root Cause & Alternative Hypotheses */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">3</span>
              <span>Likely Root Cause</span>
            </h3>
            
            <div className={`p-4 rounded-xl border ${
              report.cause_confirmed
                ? 'bg-slate-900/90 border-cyan-500/30'
                : 'bg-amber-500/10 border-amber-500/30'
            }`}>
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-sm font-bold text-white capitalize">
                  {report.likely_root_cause.split('.')[0]}
                </span>
                <span className="text-[11px] font-mono text-cyan-300 bg-slate-800 px-2 py-0.5 rounded">
                  {report.confidence_score ? `Confidence: ${(report.confidence_score * 100).toFixed(1)}%` : 'Rule-Validated'}
                </span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                {report.likely_root_cause}
              </p>

              {!report.cause_confirmed && (
                <div className="mt-3 p-2.5 bg-amber-500/15 border border-amber-500/20 rounded-lg text-amber-200 text-xs flex items-center space-x-2">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>
                    <strong>Cause not confirmed:</strong> Observed evidence does not fully satisfy all threshold criteria. Execute secondary diagnostics below.
                  </span>
                </div>
              )}
            </div>

            {/* Alternative Hypotheses */}
            {report.alternative_hypotheses && report.alternative_hypotheses.length > 0 && (
              <div className="pt-2">
                <div className="text-[11px] font-semibold text-slate-400 mb-1.5">Alternative Plausible Causes:</div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {report.alternative_hypotheses.map((alt, i) => (
                    <div key={i} className="bg-slate-900/60 border border-slate-800 p-2.5 rounded-lg text-xs flex justify-between items-center">
                      <span className="text-slate-300">{alt.hypothesis || alt.cause}</span>
                      <span className="font-mono text-cyan-400 font-semibold">
                        {(alt.confidence * 100).toFixed(1)}% overlap
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* 4. Immediate Actions */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">4</span>
              <span>Immediate Actions (P0 / P1)</span>
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {(report.immediate_actions || report.remediation_roadmap || []).map((action, i) => (
                <div key={i} className="bg-slate-900/80 border border-slate-800 p-3.5 rounded-xl text-xs space-y-1">
                  <div className="flex items-center space-x-1.5 font-semibold text-emerald-400">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Action Item #{i + 1}</span>
                  </div>
                  <p className="text-slate-300 leading-relaxed">{action}</p>
                </div>
              ))}
            </div>
          </div>

          {/* 5. Step-by-Step Resolution & Interactive Checklist */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
                <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">5</span>
                <span>Step-by-Step Resolution Instructions & Checklist</span>
              </h3>
              <span className="text-[11px] text-slate-400">
                Click checkbox to mark step verified
              </span>
            </div>

            <div className="space-y-3">
              {report.step_by_step_resolution && report.step_by_step_resolution.length > 0 ? (
                report.step_by_step_resolution.map((step, idx) => {
                  const checkItem = checklist.find((c) => c.id === `chk_${idx + 1}`);
                  const isDone = checkItem?.is_completed || false;

                  return (
                    <div
                      key={idx}
                      className={`border rounded-xl p-4 transition-all ${
                        isDone
                          ? 'bg-emerald-950/20 border-emerald-500/30'
                          : 'bg-slate-900/80 border-slate-800'
                      }`}
                    >
                      <div className="flex items-start justify-between gap-3 mb-2">
                        <div className="flex items-center space-x-3">
                          <button
                            type="button"
                            onClick={() => handleToggleChecklist(`chk_${idx + 1}`)}
                            className="text-slate-400 hover:text-cyan-400 transition-colors cursor-pointer"
                          >
                            {isDone ? (
                              <CheckSquare className="w-5 h-5 text-emerald-400" />
                            ) : (
                              <Square className="w-5 h-5 text-slate-500" />
                            )}
                          </button>
                          <div>
                            <div className="text-xs font-bold text-white flex items-center space-x-2">
                              <span>Step {step.step_number}: {step.title}</span>
                              <span
                                className={`text-[10px] font-mono px-2 py-0.2 rounded border ${
                                  step.is_read_only
                                    ? 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20'
                                    : 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                                }`}
                              >
                                {step.is_read_only ? 'READ-ONLY DIAGNOSTIC' : 'STATE MODIFYING'}
                              </span>
                              <span className="text-[10px] text-slate-400">Risk: {step.risk_level}</span>
                            </div>
                          </div>
                        </div>
                      </div>

                      <p className="text-xs text-slate-300 ml-8 leading-relaxed mb-3">
                        {step.action}
                      </p>

                      {step.command && (
                        <div className="ml-8 bg-slate-950 border border-slate-800 rounded-lg p-2.5 flex items-center justify-between font-mono text-xs">
                          <span className="text-cyan-300 select-all">$ {step.command}</span>
                          <button
                            onClick={() => handleCopyCommand(step.command!, idx)}
                            className="text-slate-400 hover:text-white p-1 rounded hover:bg-slate-800 transition-colors cursor-pointer ml-2"
                            title="Copy command to clipboard"
                          >
                            {copiedIndex === idx ? (
                              <Check className="w-4 h-4 text-emerald-400" />
                            ) : (
                              <Copy className="w-4 h-4" />
                            )}
                          </button>
                        </div>
                      )}

                      {step.expected_result && (
                        <div className="ml-8 mt-2 text-[11px] text-slate-400 italic">
                          Expected result: {step.expected_result}
                        </div>
                      )}
                    </div>
                  );
                })
              ) : (
                <div className="text-xs text-slate-500 p-4">Standard monitoring verification steps apply.</div>
              )}
            </div>
          </div>

          {/* 6. Permanent Fix */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">6</span>
              <span>Recommended Permanent Fix</span>
            </h3>
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 text-xs text-slate-200 leading-relaxed">
              {report.permanent_fix}
            </div>
          </div>

          {/* 7. How to Verify the Fix */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">7</span>
              <span>How to Verify the Fix (Measurable SLA Criteria)</span>
            </h3>

            <div className="border border-slate-800 rounded-xl overflow-hidden">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-900 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-800">
                  <tr>
                    <th className="py-2.5 px-4">Metric / Health Criterion</th>
                    <th className="py-2.5 px-4">Target SLA Value</th>
                    <th className="py-2.5 px-4">Current Pre-Fix Value</th>
                    <th className="py-2.5 px-4">Verification Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-medium">
                  {report.how_to_verify_fix && report.how_to_verify_fix.length > 0 ? (
                    report.how_to_verify_fix.map((crit, idx) => (
                      <tr key={idx} className="hover:bg-slate-800/20">
                        <td className="py-2.5 px-4 font-mono text-cyan-400">{crit.metric.replace('_', ' ')}</td>
                        <td className="py-2.5 px-4 text-emerald-400 font-mono font-semibold">{crit.target_value}</td>
                        <td className="py-2.5 px-4 text-slate-300 font-mono">{crit.current_value}</td>
                        <td className="py-2.5 px-4">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                            crit.status === 'passed' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                          }`}>
                            {crit.status}
                          </span>
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={4} className="py-4 text-center text-slate-500 text-xs">
                        All SLA criteria satisfied.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>

          {/* 8. Prevention */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">8</span>
              <span>Prevention Strategy</span>
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {(report.prevention || []).map((p, i) => (
                <div key={i} className="bg-slate-900/60 border border-slate-800 p-3 rounded-lg text-xs text-slate-300">
                  • {p}
                </div>
              ))}
            </div>
          </div>

          {/* 9. Expected Outcome */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">9</span>
              <span>Expected Outcome</span>
            </h3>
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 text-xs text-slate-200 leading-relaxed">
              {report.expected_outcome}
            </div>
          </div>

          {/* 10. Risk and Rollback Notes */}
          <div className="space-y-2">
            <h3 className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center space-x-2">
              <span className="w-5 h-5 rounded-md bg-cyan-500/10 text-cyan-400 flex items-center justify-center text-[10px] font-bold">10</span>
              <span>Risk and Rollback Notes</span>
            </h3>
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 text-xs text-slate-200 leading-relaxed">
              {report.risk_and_rollback_notes}
            </div>
          </div>

          {/* Footer Signoff */}
          <div className="pt-5 border-t border-slate-800 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 text-[11px] text-slate-500 font-mono">
            <span>Data Provenance: {report.data_provenance}</span>
            <span>MindX Automated SRE Diagnostic System</span>
          </div>
        </div>
      )}

      {/* Confirmation Modal to Mark Resolved */}
      {isResolveModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#0f172a] border border-slate-800 rounded-2xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center space-x-3 text-amber-400">
              <AlertOctagon className="w-6 h-6 shrink-0" />
              <h3 className="text-sm font-bold text-white">Confirm Incident Resolution</h3>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              Before marking incident <b className="text-white font-mono">{activeId}</b> as <strong>Resolved</strong>, confirm that:
            </p>
            <ul className="text-xs text-slate-400 space-y-1.5 list-disc pl-5">
              <li>All measurable verification criteria have returned to nominal SLA levels.</li>
              <li>Troubleshooting instructions were validated by the on-call engineer.</li>
              <li>Active candidates are no longer encountering timeout errors.</li>
            </ul>
            <div className="flex justify-end space-x-3 pt-3 border-t border-slate-800">
              <button
                type="button"
                onClick={() => setIsResolveModalOpen(false)}
                className="px-3 py-1.5 rounded-lg text-xs text-slate-400 hover:text-white hover:bg-slate-800 cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => applyStatusChange('resolved')}
                className="px-4 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-500 text-white shadow-md cursor-pointer"
              >
                Confirm & Mark Resolved
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

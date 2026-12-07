import React, { useState, useMemo } from 'react';
import {
  Search,
  AlertOctagon,
  ArrowUpRight,
  X,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';
import { Incident } from '../services/api';

interface IncidentsViewProps {
  incidents: Incident[];
  onSelectIncident: (inc: Incident) => void;
  onOpenReport: (incId: string) => void;
}

export const IncidentsView: React.FC<IncidentsViewProps> = ({
  incidents,
  onSelectIncident,
  onOpenReport,
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [severityFilter, setSeverityFilter] = useState('all');
  const [causeFilter, setCauseFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');
  const [sortBy, setSortBy] = useState<'timestamp_desc' | 'timestamp_asc' | 'rt_desc' | 'conf_desc'>('timestamp_desc');
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 12;

  const filtered = useMemo(() => {
    return incidents.filter((inc) => {
      const matchesSearch =
        inc.incident_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
        inc.predicted_root_cause.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (inc.student_complaint && inc.student_complaint.toLowerCase().includes(searchTerm.toLowerCase()));

      const matchesSeverity = severityFilter === 'all' || inc.severity.toLowerCase() === severityFilter.toLowerCase();
      const matchesCause = causeFilter === 'all' || inc.predicted_root_cause === causeFilter;
      const matchesStatus = statusFilter === 'all' || (inc.status && inc.status.toLowerCase() === statusFilter.toLowerCase());

      return matchesSearch && matchesSeverity && matchesCause && matchesStatus;
    }).sort((a, b) => {
      if (sortBy === 'timestamp_desc') {
        return new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime();
      } else if (sortBy === 'timestamp_asc') {
        return new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime();
      } else if (sortBy === 'rt_desc') {
        const rtA = a.metrics?.response_time_ms || 0;
        const rtB = b.metrics?.response_time_ms || 0;
        return rtB - rtA;
      } else if (sortBy === 'conf_desc') {
        const confA = a.confidence || 0;
        const confB = b.confidence || 0;
        return confB - confA;
      }
      return 0;
    });
  }, [incidents, searchTerm, severityFilter, causeFilter, statusFilter, sortBy]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const paginatedItems = useMemo(() => {
    const start = (currentPage - 1) * pageSize;
    return filtered.slice(start, start + pageSize);
  }, [filtered, currentPage, pageSize]);

  const clearFilters = () => {
    setSearchTerm('');
    setSeverityFilter('all');
    setCauseFilter('all');
    setStatusFilter('all');
    setSortBy('timestamp_desc');
    setCurrentPage(1);
  };

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Incident Explorer</h2>
          <p className="text-xs text-slate-400">
            Search, filter, and inspect operational portal slowdown incidents across examination intervals.
          </p>
        </div>
        <div className="text-xs text-slate-400 font-mono">
          Showing <span className="text-cyan-400 font-semibold">{filtered.length}</span> of {incidents.length} recorded events
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-[#0f172a] border border-slate-800 p-4 rounded-xl flex flex-col xl:flex-row items-center justify-between gap-3 shadow-sm">
        {/* Search Input */}
        <div className="relative w-full xl:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search by ID, cause, or student ticket..."
            value={searchTerm}
            onChange={(e) => {
              setSearchTerm(e.target.value);
              setCurrentPage(1);
            }}
            className="w-full bg-slate-900 border border-slate-700/80 rounded-lg pl-9 pr-8 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono"
          />
          {searchTerm && (
            <button
              onClick={() => {
                setSearchTerm('');
                setCurrentPage(1);
              }}
              className="absolute right-2.5 top-2.5 text-slate-500 hover:text-slate-300"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}
        </div>

        {/* Filters Group */}
        <div className="flex flex-wrap items-center gap-2.5 w-full xl:w-auto">
          {/* Severity Dropdown */}
          <div className="flex items-center space-x-1.5 text-xs">
            <span className="text-slate-400">Severity:</span>
            <select
              value={severityFilter}
              onChange={(e) => {
                setSeverityFilter(e.target.value);
                setCurrentPage(1);
              }}
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="all">All Severities</option>
              <option value="critical">Critical</option>
              <option value="warning">Warning</option>
              <option value="healthy">Healthy</option>
            </select>
          </div>

          {/* Root Cause Dropdown */}
          <div className="flex items-center space-x-1.5 text-xs">
            <span className="text-slate-400">Cause:</span>
            <select
              value={causeFilter}
              onChange={(e) => {
                setCauseFilter(e.target.value);
                setCurrentPage(1);
              }}
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="all">All Root Causes</option>
              <option value="database_bottleneck">Database Bottleneck</option>
              <option value="cpu_overload">CPU Overload</option>
              <option value="memory_pressure">Memory Pressure</option>
              <option value="network_congestion">Network Congestion</option>
              <option value="application_failure">Application Failure</option>
              <option value="normal">Normal Operation</option>
            </select>
          </div>

          {/* Status Dropdown */}
          <div className="flex items-center space-x-1.5 text-xs">
            <span className="text-slate-400">Status:</span>
            <select
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value);
                setCurrentPage(1);
              }}
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="all">All Statuses</option>
              <option value="open">Open</option>
              <option value="investigating">Investigating</option>
              <option value="mitigated">Mitigated</option>
              <option value="resolved">Resolved</option>
            </select>
          </div>

          {/* Sort By Dropdown */}
          <div className="flex items-center space-x-1.5 text-xs">
            <span className="text-slate-400">Sort:</span>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="timestamp_desc">Newest First</option>
              <option value="timestamp_asc">Oldest First</option>
              <option value="rt_desc">Highest Latency</option>
              <option value="conf_desc">Highest Confidence</option>
            </select>
          </div>

          {(searchTerm || severityFilter !== 'all' || causeFilter !== 'all' || statusFilter !== 'all') && (
            <button
              onClick={clearFilters}
              className="text-xs text-cyan-400 hover:text-cyan-300 underline font-medium cursor-pointer ml-1"
            >
              Reset
            </button>
          )}
        </div>
      </div>

      {/* Incidents Table */}
      <div className="bg-[#0f172a] border border-slate-800 rounded-xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/80 text-slate-400 uppercase text-[10px] font-semibold tracking-wider border-b border-slate-800">
              <tr>
                <th className="py-3 px-4">Incident ID</th>
                <th className="py-3 px-4">Timestamp</th>
                <th className="py-3 px-4">Severity</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Predicted Cause</th>
                <th className="py-3 px-4">Confidence</th>
                <th className="py-3 px-4">Key Telemetry Metrics</th>
                <th className="py-3 px-4">Student Complaint</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-medium">
              {paginatedItems.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-12 text-center text-slate-500 text-xs">
                    <div className="flex flex-col items-center justify-center space-y-2">
                      <AlertOctagon className="w-8 h-8 text-slate-600" />
                      <p>No incidents match the active filter criteria.</p>
                      <button
                        onClick={clearFilters}
                        className="text-xs bg-slate-800 hover:bg-slate-700 text-cyan-400 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
                      >
                        Clear Active Filters
                      </button>
                    </div>
                  </td>
                </tr>
              ) : (
                paginatedItems.map((inc) => {
                  const isCrit = inc.severity === 'critical';
                  const isWarn = inc.severity === 'warning';
                  const badgeColor = isCrit
                    ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                    : isWarn
                    ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                    : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';

                  const st = (inc.status || 'investigating').toLowerCase();
                  const statusBadge =
                    st === 'resolved'
                      ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                      : st === 'mitigated'
                      ? 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20'
                      : 'bg-amber-500/10 text-amber-400 border-amber-500/20';

                  const m = inc.metrics || ({} as any);

                  return (
                    <tr
                      key={inc.incident_id}
                      className="hover:bg-slate-800/40 transition-colors cursor-pointer"
                      onClick={() => onSelectIncident(inc)}
                    >
                      <td className="py-3 px-4 font-mono font-semibold text-cyan-400">
                        {inc.incident_id}
                      </td>
                      <td className="py-3 px-4 text-slate-400">
                        {inc.timestamp.replace('T', ' ').slice(0, 19)}
                      </td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider border ${badgeColor}`}>
                          {inc.severity}
                        </span>
                      </td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase border ${statusBadge}`}>
                          {inc.status || 'investigating'}
                        </span>
                      </td>
                      <td className="py-3 px-4 font-semibold text-slate-200 capitalize">
                        {inc.predicted_root_cause.replace('_', ' ')}
                      </td>
                      <td className="py-3 px-4 text-slate-300 font-mono">
                        {inc.confidence ? `${(inc.confidence * 100).toFixed(1)}%` : 'Rule-based'}
                      </td>
                      <td className="py-3 px-4 text-slate-300">
                        <div className="flex items-center space-x-2 text-[11px] font-mono">
                          <span>RT: <b className="text-white">{m.response_time_ms}ms</b></span>
                          <span>•</span>
                          <span>CPU: <b className="text-white">{m.cpu_usage_pct}%</b></span>
                          <span>•</span>
                          <span>DB: <b className="text-white">{m.db_query_time_ms}ms</b></span>
                        </div>
                      </td>
                      <td className="py-3 px-4 text-slate-400 max-w-xs truncate text-[11px]">
                        {inc.student_complaint ? (
                          <span className="italic text-amber-300/80">"{inc.student_complaint}"</span>
                        ) : (
                          <span className="text-slate-600">—</span>
                        )}
                      </td>
                      <td className="py-3 px-4 text-right space-x-2" onClick={(e) => e.stopPropagation()}>
                        <button
                          onClick={() => onSelectIncident(inc)}
                          className="text-xs bg-slate-800 hover:bg-cyan-600 hover:text-white text-slate-300 px-2.5 py-1 rounded transition-colors inline-flex items-center space-x-1 cursor-pointer"
                        >
                          <span>Diagnosis</span>
                          <ArrowUpRight className="w-3 h-3" />
                        </button>
                        <button
                          onClick={() => onOpenReport(inc.incident_id)}
                          className="text-xs bg-cyan-950/60 hover:bg-cyan-600 hover:text-white text-cyan-400 border border-cyan-500/30 px-2.5 py-1 rounded transition-colors cursor-pointer"
                        >
                          AI Report
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Controls */}
        {totalPages > 1 && (
          <div className="p-3.5 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400 bg-slate-900/60">
            <div>
              Showing Page <span className="font-semibold text-white">{currentPage}</span> of{' '}
              <span className="font-semibold text-white">{totalPages}</span>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                disabled={currentPage === 1}
                className="p-1.5 rounded-lg border border-slate-800 hover:bg-slate-800 disabled:opacity-40 disabled:cursor-not-allowed text-slate-300 cursor-pointer"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <div className="flex items-center space-x-1 font-mono text-[11px]">
                {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                  let pageNum = i + 1;
                  if (totalPages > 5 && currentPage > 3) {
                    pageNum = Math.min(totalPages - 4 + i, currentPage - 2 + i);
                  }
                  return (
                    <button
                      key={pageNum}
                      onClick={() => setCurrentPage(pageNum)}
                      className={`w-7 h-7 rounded-lg font-medium transition-colors cursor-pointer ${
                        currentPage === pageNum
                          ? 'bg-cyan-600 text-white font-bold'
                          : 'hover:bg-slate-800 text-slate-400'
                      }`}
                    >
                      {pageNum}
                    </button>
                  );
                })}
              </div>
              <button
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                disabled={currentPage === totalPages}
                className="p-1.5 rounded-lg border border-slate-800 hover:bg-slate-800 disabled:opacity-40 disabled:cursor-not-allowed text-slate-300 cursor-pointer"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

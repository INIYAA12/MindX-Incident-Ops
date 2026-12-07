import React, { useState, useEffect } from 'react';
import { Search, Terminal } from 'lucide-react';
import { api, ApacheLog } from '../services/api';

export const MetricsLogsView: React.FC = () => {
  const [logs, setLogs] = useState<ApacheLog[]>([]);
  const [statusDist, setStatusDist] = useState<Record<string, number>>({});
  const [statusFilter, setStatusFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadLogs();
  }, [statusFilter]);

  const loadLogs = async () => {
    setLoading(true);
    try {
      const data = await api.getLogs(150, statusFilter);
      setLogs(data.items);
      setStatusDist(data.status_distribution);
    } catch (e) {
      console.error('Failed to load apache logs:', e);
    } finally {
      setLoading(false);
    }
  };

  const filteredLogs = logs.filter((l) => {
    const q = searchQuery.toLowerCase();
    return (
      l.client_ip.toLowerCase().includes(q) ||
      l.endpoint.toLowerCase().includes(q) ||
      l.http_method.toLowerCase().includes(q) ||
      String(l.status_code).includes(q)
    );
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white tracking-tight">Metrics & Apache Log Explorer</h2>
        <p className="text-xs text-slate-400">
          Inspect raw HTTP access logs from exam gateway servers and correlate ingress traffic spikes with latency.
        </p>
      </div>

      {/* Log Architecture Callout */}
      <div className="bg-slate-900/60 border border-cyan-500/20 p-4 rounded-xl flex items-start space-x-3 text-xs">
        <Terminal className="w-4 h-4 text-cyan-400 shrink-0 mt-0.5" />
        <p className="text-slate-300 leading-relaxed">
          <strong className="text-white">Data Engineering Boundary:</strong> Apache HTTP access logs reflect web server traffic
          (IP, HTTP status code, request duration, endpoints). In accordance with site reliability engineering best practices, CPU, memory, and database
          metrics are not artificially conflated into log records and are ingested from separate system telemetry probes.
        </p>
      </div>

      {/* Status Distribution Summary */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-[#0f172a] border border-slate-800 p-3.5 rounded-xl">
          <div className="text-[11px] text-slate-400">Total Valid Records</div>
          <div className="text-xl font-bold text-white font-mono mt-1">{logs.length}</div>
        </div>
        <div className="bg-[#0f172a] border border-slate-800 p-3.5 rounded-xl">
          <div className="text-[11px] text-emerald-400">HTTP 200 OK</div>
          <div className="text-xl font-bold text-emerald-400 font-mono mt-1">{statusDist['200'] || 0}</div>
        </div>
        <div className="bg-[#0f172a] border border-slate-800 p-3.5 rounded-xl">
          <div className="text-[11px] text-rose-400">HTTP 5xx Server Errors</div>
          <div className="text-xl font-bold text-rose-400 font-mono mt-1">
            {(statusDist['500'] || 0) + (statusDist['502'] || 0) + (statusDist['504'] || 0)}
          </div>
        </div>
        <div className="bg-[#0f172a] border border-slate-800 p-3.5 rounded-xl">
          <div className="text-[11px] text-amber-400">HTTP 4xx Client Errors</div>
          <div className="text-xl font-bold text-amber-400 font-mono mt-1">
            {(statusDist['400'] || 0) + (statusDist['408'] || 0)}
          </div>
        </div>
      </div>

      {/* Filter and Search */}
      <div className="bg-[#0f172a] border border-slate-800 p-4 rounded-xl flex flex-col md:flex-row items-center justify-between gap-3">
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search IP, endpoint (e.g. /exam/submit)..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-900 border border-slate-700/80 rounded-lg pl-9 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div className="flex items-center space-x-2 text-xs">
          <span className="text-slate-400">Status Code Filter:</span>
          {['all', '5xx', '4xx', '200'].map((f) => (
            <button
              key={f}
              onClick={() => setStatusFilter(f)}
              className={`px-3 py-1.5 rounded-lg font-medium transition-colors uppercase text-[11px] ${
                statusFilter === f
                  ? 'bg-cyan-600 text-white shadow-sm'
                  : 'bg-slate-900 border border-slate-700 text-slate-400 hover:text-white'
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {/* Logs Table */}
      <div className="bg-[#0f172a] border border-slate-800 rounded-xl overflow-hidden shadow-lg">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-900/80 text-slate-400 uppercase text-[10px] font-semibold tracking-wider border-b border-slate-800 font-sans">
              <tr>
                <th className="py-3 px-4">Client IP</th>
                <th className="py-3 px-4">Timestamp (ISO)</th>
                <th className="py-3 px-4">Method</th>
                <th className="py-3 px-4">Endpoint</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Duration</th>
                <th className="py-3 px-4">Payload</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-medium">
              {loading ? (
                <tr>
                  <td colSpan={7} className="py-10 text-center text-slate-400 font-sans text-xs">
                    Loading access log telemetry...
                  </td>
                </tr>
              ) : filteredLogs.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-10 text-center text-slate-500 font-sans text-xs">
                    No log lines match the filter.
                  </td>
                </tr>
              ) : (
                filteredLogs.map((l, i) => {
                  const is5xx = l.status_code >= 500;
                  const is4xx = l.status_code >= 400 && l.status_code < 500;
                  const statusBadge = is5xx
                    ? 'bg-rose-500/10 text-rose-400 border border-rose-500/30'
                    : is4xx
                    ? 'bg-amber-500/10 text-amber-400 border border-amber-500/30'
                    : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30';

                  return (
                    <tr key={i} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-2.5 px-4 text-cyan-400">{l.client_ip}</td>
                      <td className="py-2.5 px-4 text-slate-400 text-[11px]">{l.timestamp_iso}</td>
                      <td className="py-2.5 px-4">
                        <span className="text-[10px] bg-slate-800 px-1.5 py-0.5 rounded text-slate-300 font-semibold">
                          {l.http_method}
                        </span>
                      </td>
                      <td className="py-2.5 px-4 text-slate-200">{l.endpoint}</td>
                      <td className="py-2.5 px-4">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${statusBadge}`}>
                          {l.status_code}
                        </span>
                      </td>
                      <td className="py-2.5 px-4">
                        <span className={l.response_time_ms > 800 ? 'text-rose-400 font-bold' : 'text-slate-300'}>
                          {l.response_time_ms} ms
                        </span>
                      </td>
                      <td className="py-2.5 px-4 text-slate-400 text-[11px]">{l.bytes_transferred} bytes</td>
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

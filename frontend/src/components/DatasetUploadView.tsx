import React, { useState, useEffect } from 'react';
import { UploadCloud, CheckCircle2, AlertTriangle, HardDrive, Check } from 'lucide-react';
import { api } from '../services/api';

export const DatasetUploadView: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<any | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [datasetsSummary, setDatasetsSummary] = useState<any | null>(null);

  useEffect(() => {
    loadSummary();
  }, []);

  const loadSummary = async () => {
    try {
      const summary = await api.getDatasetsSummary();
      setDatasetsSummary(summary);
    } catch (e) {
      console.error('Failed to load dataset summary:', e);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (!file.name.endsWith('.csv')) {
        setErrorMsg('Please select a valid CSV file.');
        return;
      }
      setSelectedFile(file);
      setErrorMsg(null);
      setUploadResult(null);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setUploading(true);
    setErrorMsg(null);
    try {
      const res = await api.uploadDataset(selectedFile);
      setUploadResult(res);
      loadSummary();
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to upload and validate CSV.');
    } finally {
      setUploading(false);
    }
  };

  const categoryDescriptions: Record<string, { label: string; desc: string; badge: string; color: string }> = {
    raw: {
      label: 'Raw Telemetry & Server Logs',
      desc: 'Raw Apache Combined Log Format streams and unparsed traces.',
      badge: 'Unprocessed Source',
      color: 'text-amber-400 border-amber-500/20 bg-amber-500/10'
    },
    synthetic: {
      label: 'Synthetic Benchmark Datasets',
      desc: 'Bounded-Gaussian simulated telemetry & redacted student complaints.',
      badge: 'Benchmark Generator',
      color: 'text-cyan-400 border-cyan-500/20 bg-cyan-500/10'
    },
    processed: {
      label: 'Processed & Featurized Datasets',
      desc: 'Cleaned, scaled, and labeled CSV/JSON data used by ML models.',
      badge: 'ML Ready',
      color: 'text-emerald-400 border-emerald-500/20 bg-emerald-500/10'
    },
    uploads: {
      label: 'Custom User Uploads',
      desc: 'Dynamically ingested external metric CSV files tested against pipeline.',
      badge: 'User Ingested',
      color: 'text-purple-400 border-purple-500/20 bg-purple-500/10'
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white tracking-tight">Dataset Ingestion & Provenance</h2>
        <p className="text-xs text-slate-400">
          Upload custom monitoring metrics CSV files. The data engineering pipeline validates schemas, checks data integrity, and runs sample anomaly inference.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Dropzone (2 Cols) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-[#0f172a] border-2 border-dashed border-slate-700 hover:border-cyan-500/60 rounded-xl p-8 text-center transition-colors">
            <input
              type="file"
              id="csvUpload"
              accept=".csv"
              onChange={handleFileChange}
              className="hidden"
            />
            <label htmlFor="csvUpload" className="cursor-pointer flex flex-col items-center space-y-3">
              <div className="w-12 h-12 rounded-xl bg-cyan-500/10 text-cyan-400 flex items-center justify-center">
                <UploadCloud className="w-6 h-6" />
              </div>
              <div>
                <div className="text-sm font-semibold text-slate-100">
                  {selectedFile ? selectedFile.name : 'Click to select or drag and drop monitoring CSV'}
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  Expected schema: active_users, response_time_ms, cpu_usage_pct, memory_usage_pct, db_query_time_ms, network_latency_ms, bandwidth_usage_pct, error_count
                </p>
              </div>
              <span className="text-[11px] font-mono text-slate-500 bg-slate-900 border border-slate-800 px-3 py-1 rounded-full">
                Max file size: 10 MB • Standard UTF-8 CSV
              </span>
            </label>

            {selectedFile && (
              <div className="mt-4 pt-4 border-t border-slate-800 flex items-center justify-between">
                <div className="text-left text-xs">
                  <div className="font-semibold text-slate-200">{selectedFile.name}</div>
                  <div className="text-slate-500 font-mono">{(selectedFile.size / 1024).toFixed(1)} KB</div>
                </div>
                <button
                  onClick={handleUpload}
                  disabled={uploading}
                  className="bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs px-4 py-2 rounded-lg transition-colors flex items-center space-x-2 shadow-md shadow-cyan-600/20 cursor-pointer"
                >
                  {uploading ? (
                    <>
                      <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      <span>Validating Schema...</span>
                    </>
                  ) : (
                    <>
                      <Check className="w-3.5 h-3.5" />
                      <span>Ingest & Validate</span>
                    </>
                  )}
                </button>
              </div>
            )}
          </div>

          {errorMsg && (
            <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{errorMsg}</span>
            </div>
          )}

          {/* Validation Result */}
          {uploadResult && (
            <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5 shadow-lg space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-800">
                <div className="flex items-center space-x-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span className="font-semibold text-sm text-white">Validation Report: {uploadResult.filename}</span>
                </div>
                <span className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-[10px] font-bold px-2.5 py-0.5 rounded-full uppercase">
                  {uploadResult.schema_status}
                </span>
              </div>

              <div className="grid grid-cols-3 gap-3 text-xs">
                <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                  <div className="text-slate-400 text-[11px]">Valid Records</div>
                  <div className="text-lg font-bold font-mono text-emerald-400 mt-1">{uploadResult.valid_rows}</div>
                </div>
                <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                  <div className="text-slate-400 text-[11px]">Malformed Rows</div>
                  <div className="text-lg font-bold font-mono text-amber-400 mt-1">{uploadResult.malformed_rows}</div>
                </div>
                <div className="bg-slate-900 p-3 rounded-lg border border-slate-800">
                  <div className="text-slate-400 text-[11px]">Missing Required Columns</div>
                  <div className="text-lg font-bold font-mono text-cyan-400 mt-1">
                    {uploadResult.missing_columns_detected?.length || 0}
                  </div>
                </div>
              </div>

              {/* Sample analyzed rows */}
              {uploadResult.sample_analyzed && uploadResult.sample_analyzed.length > 0 && (
                <div>
                  <h4 className="text-xs font-semibold text-slate-300 mb-2">Sample Inference Results:</h4>
                  <div className="space-y-2">
                    {uploadResult.sample_analyzed.map((rec: any, idx: number) => (
                      <div key={idx} className="bg-slate-900/60 p-2.5 rounded-lg border border-slate-800 flex items-center justify-between text-xs">
                        <span className="font-mono text-cyan-400">{rec.incident_id}</span>
                        <span className="capitalize text-slate-300">{rec.predicted_root_cause.replace('_', ' ')}</span>
                        <span className="font-mono text-slate-400">Score: {(rec.anomaly_score * 100).toFixed(0)}%</span>
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                          rec.severity === 'critical' ? 'bg-rose-500/10 text-rose-400' : 'bg-emerald-500/10 text-emerald-400'
                        }`}>
                          {rec.severity}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Existing Datasets on Disk with Provenance (1 Col) */}
        <div className="bg-[#0f172a] border border-slate-800 rounded-xl p-5 flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-semibold text-white flex items-center space-x-2 mb-1">
              <HardDrive className="w-4 h-4 text-cyan-400" />
              <span>Workspace Dataset Repositories</span>
            </h3>
            <p className="text-xs text-slate-400 mb-4">Real files indexed on disk with verified provenance.</p>

            <div className="space-y-3.5">
              {datasetsSummary ? (
                Object.entries(datasetsSummary).map(([folder, files]: [string, any]) => {
                  const meta = categoryDescriptions[folder] || {
                    label: folder,
                    desc: 'Workspace repository',
                    badge: 'Dataset',
                    color: 'text-slate-400 border-slate-700 bg-slate-800'
                  };

                  return (
                    <div key={folder} className="bg-slate-900/60 p-3 rounded-lg border border-slate-800/80">
                      <div className="flex items-center justify-between mb-1">
                        <div className="text-[11px] font-semibold text-slate-200">
                          {meta.label}
                        </div>
                        <span className={`text-[9px] font-mono font-bold px-1.5 py-0.2 rounded border ${meta.color}`}>
                          {meta.badge}
                        </span>
                      </div>
                      <p className="text-[10px] text-slate-400 mb-2 leading-relaxed">{meta.desc}</p>
                      
                      {files.length === 0 ? (
                        <div className="text-[10px] text-slate-600 italic">No files in repository</div>
                      ) : (
                        <div className="space-y-1">
                          {files.map((f: any) => (
                            <div key={f.name} className="flex justify-between items-center text-xs bg-slate-950/40 px-2 py-1 rounded border border-slate-800/40">
                              <span className="font-mono text-cyan-300 text-[11px] truncate max-w-[150px]">{f.name}</span>
                              <span className="text-[10px] text-slate-400 font-mono">{f.size_kb} KB</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })
              ) : (
                <div className="text-xs text-slate-500 py-4 text-center">Loading datasets metadata...</div>
              )}
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800 text-[10px] text-slate-500 leading-tight">
            Compliance: Adheres to data provenance tracking. Synthetic data is clearly isolated from observed logs.
          </div>
        </div>
      </div>
    </div>
  );
};

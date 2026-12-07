/**
 * API Client for MindX - Exam Portal Slowdown Root-Cause Analysis System
 * Connects frontend to the FastAPI backend with transparent demo fallback handling.
 */

const BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api';

export interface MetricInput {
  active_users: number;
  response_time_ms: number;
  cpu_usage_pct: number;
  memory_usage_pct: number;
  db_query_time_ms: number;
  network_latency_ms: number;
  bandwidth_usage_pct: number;
  error_count: number;
  student_complaint?: string;
}

export interface EvidenceItem {
  metric: string;
  observed_value: number;
  threshold?: number;
  difference?: number;
  severity?: 'critical' | 'warning' | 'info';
  explanation: string;
}

export interface AlternativeCause {
  hypothesis?: string;
  cause?: string;
  confidence: number;
  margin_difference?: number;
  rationale?: string;
}

export interface ResolutionStep {
  step_number: number;
  title: string;
  action: string;
  command?: string;
  is_read_only: boolean;
  expected_result: string;
  what_if_differs?: string;
  risk_level: string;
  environment?: string;
}

export interface VerificationCriterion {
  metric: string;
  target_value: string;
  current_value: string;
  status: string;
}

export interface ChecklistItem {
  id: string;
  title: string;
  is_completed: boolean;
  completed_at?: string | null;
}

export interface Incident {
  incident_id: string;
  timestamp: string;
  anomaly_detected: boolean;
  anomaly_score: number;
  severity: 'healthy' | 'warning' | 'critical';
  status: 'open' | 'investigating' | 'mitigated' | 'resolved' | string;
  predicted_root_cause: string;
  confidence?: number;
  is_uncertain: boolean;
  metrics: MetricInput;
  evidence: EvidenceItem[];
  alternative_causes: AlternativeCause[];
  recommended_actions: string[];
  student_complaint?: string;
  resolution_checklist?: ChecklistItem[];
  notes?: string | null;
  analysis_source: string;
  data_provenance: string;
}

export interface Alert {
  alert_id: string;
  incident_id?: string;
  timestamp: string;
  severity: 'critical' | 'warning' | 'info';
  title: string;
  message: string;
  status: 'active' | 'acknowledged' | 'resolved';
  metric_trigger?: string;
}

export interface DashboardSummary {
  total_monitored_incidents: number;
  normal_events_count: number;
  anomalous_events_count: number;
  critical_alerts_count: number;
  warning_alerts_count: number;
  active_alerts_count: number;
  avg_response_time_ms: number;
  avg_cpu_usage_pct: number;
  avg_memory_usage_pct: number;
  avg_db_query_time_ms: number;
  avg_network_latency_ms: number;
  total_errors: number;
  root_cause_distribution: Record<string, number>;
  recent_trend: Array<{
    timestamp: string;
    response_time_ms: number;
    cpu_usage_pct: number;
    db_query_time_ms: number;
    error_count: number;
    root_cause: string;
    severity: string;
  }>;
  system_health_status: string;
}

export interface TimelineEvent {
  time_offset: string;
  phase: string;
  description: string;
  severity: string;
}

export interface IncidentReport {
  report_id: string;
  incident_id: string;
  generated_at: string;
  severity: string;
  status: string;
  problem_identified: string;
  evidence: EvidenceItem[];
  log_evidence?: Array<{
    client_ip: string;
    timestamp_iso: string;
    http_method: string;
    endpoint: string;
    status_code: number;
    response_time_ms: number;
    error_type: string;
  }>;
  likely_root_cause: string;
  confidence_score?: number;
  cause_confirmed: boolean;
  alternative_hypotheses: AlternativeCause[];
  immediate_actions: string[];
  step_by_step_resolution: ResolutionStep[];
  permanent_fix: string;
  how_to_verify_fix: VerificationCriterion[];
  prevention: string[];
  expected_outcome: string;
  risk_and_rollback_notes: string;
  resolution_checklist: ChecklistItem[];
  ai_engine: string;
  data_provenance: string;

  // Backward compatibility
  executive_summary?: string;
  root_cause_diagnosis?: string;
  student_complaint_impact?: string;
  timeline?: TimelineEvent[];
  telemetry_evidence?: EvidenceItem[];
  remediation_roadmap?: string[];
}

export interface ApacheLog {
  client_ip: string;
  timestamp_iso: string;
  http_method: string;
  endpoint: string;
  status_code: number;
  bytes_transferred: number;
  response_time_ms: number;
  is_error: boolean;
  error_type: string;
  provenance: string;
}

export interface UserProfile {
  id: string;
  username: string;
  email: string;
  full_name: string;
  role: string;
  avatar_url?: string;
}

function getToken(): string | null {
  return localStorage.getItem('mindx_token');
}

function clearAuthStorage(): void {
  localStorage.removeItem('mindx_token');
  localStorage.removeItem('mindx_user');
}

async function authFetch(url: string, options: RequestInit = {}): Promise<Response> {
  const token = getToken();
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  const res = await fetch(url, { ...options, headers });
  if (res.status === 401) {
    clearAuthStorage();
  }
  return res;
}

async function parseErrorDetail(res: Response, fallback: string): Promise<string> {
  const err = await res.json().catch(() => null);
  return err?.detail || fallback;
}

export const api = {
  // --- Auth Endpoints ---
  async login(username: string, password: string): Promise<{ access_token: string; user: UserProfile }> {
    const res = await fetch(`${BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Authentication failed'));
    }
    const data = await res.json();
    localStorage.setItem('mindx_token', data.access_token);
    localStorage.setItem('mindx_user', JSON.stringify(data.user));
    return data;
  },

  async demoLogin(): Promise<{ access_token: string; user: UserProfile }> {
    const res = await fetch(`${BASE_URL}/auth/demo-login`, {
      method: 'POST',
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Demo login failed or disabled'));
    }
    const data = await res.json();
    localStorage.setItem('mindx_token', data.access_token);
    localStorage.setItem('mindx_user', JSON.stringify(data.user));
    return data;
  },

  async getMe(): Promise<UserProfile> {
    const res = await authFetch(`${BASE_URL}/auth/me`);
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Session expired'));
    }
    const user = await res.json();
    localStorage.setItem('mindx_user', JSON.stringify(user));
    return user;
  },

  getCurrentUser(): UserProfile | null {
    const raw = localStorage.getItem('mindx_user');
    const token = getToken();
    if (!raw || !token) return null;
    try {
      return JSON.parse(raw);
    } catch {
      return null;
    }
  },

  async logout(): Promise<void> {
    try {
      await authFetch(`${BASE_URL}/auth/logout`, { method: 'POST' });
    } catch {
      // Ignore network errors on logout
    } finally {
      clearAuthStorage();
    }
  },

  // --- Health & Dashboard ---
  async getHealth() {
    const res = await fetch(`${BASE_URL}/health`);
    if (!res.ok) throw new Error(`Health check failed: ${res.statusText}`);
    return res.json();
  },

  async getDashboardSummary(): Promise<DashboardSummary> {
    const res = await authFetch(`${BASE_URL}/dashboard/summary`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load dashboard summary'));
    return res.json();
  },

  // --- Incidents ---
  async getIncidents(limit = 100, severity?: string, rootCause?: string): Promise<{ total: number; items: Incident[] }> {
    let url = `${BASE_URL}/incidents?limit=${limit}`;
    if (severity && severity !== 'all') url += `&severity=${encodeURIComponent(severity)}`;
    if (rootCause && rootCause !== 'all') url += `&root_cause=${encodeURIComponent(rootCause)}`;
    const res = await authFetch(url);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load incidents'));
    return res.json();
  },

  async getIncidentById(incidentId: string): Promise<Incident> {
    const res = await authFetch(`${BASE_URL}/incidents/${encodeURIComponent(incidentId)}`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, `Incident ${incidentId} not found`));
    return res.json();
  },

  async updateIncidentStatus(incidentId: string, status: string, notes?: string): Promise<Incident> {
    const res = await authFetch(`${BASE_URL}/incidents/${encodeURIComponent(incidentId)}/status`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status, notes }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to update incident status'));
    return res.json();
  },

  async updateIncidentChecklist(incidentId: string, checklist: ChecklistItem[]): Promise<Incident> {
    const res = await authFetch(`${BASE_URL}/incidents/${encodeURIComponent(incidentId)}/checklist`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ checklist }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to update resolution checklist'));
    return res.json();
  },

  async analyzeMetrics(payload: { incident_id?: string; timestamp?: string; metrics: MetricInput }): Promise<Incident> {
    const res = await authFetch(`${BASE_URL}/incidents/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to analyze metrics'));
    return res.json();
  },

  // --- Alerts ---
  async getAlerts(status?: string): Promise<{ total: number; active_count: number; items: Alert[] }> {
    let url = `${BASE_URL}/alerts`;
    if (status) url += `?status=${encodeURIComponent(status)}`;
    const res = await authFetch(url);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load alerts'));
    return res.json();
  },

  async updateAlertStatus(alertId: string, status: 'acknowledged' | 'resolved'): Promise<any> {
    const res = await authFetch(`${BASE_URL}/alerts/${encodeURIComponent(alertId)}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status }),
    });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to update alert status'));
    return res.json();
  },

  // --- Reports & PDF Export ---
  async getReport(incidentId: string): Promise<IncidentReport> {
    const res = await authFetch(`${BASE_URL}/reports/${encodeURIComponent(incidentId)}`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, `Failed to load report for ${incidentId}`));
    return res.json();
  },

  async regenerateReport(incidentId: string): Promise<IncidentReport> {
    const res = await authFetch(`${BASE_URL}/reports/generate/${encodeURIComponent(incidentId)}`, { method: 'POST' });
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to generate report'));
    return res.json();
  },

  async downloadReportPdf(incidentId: string): Promise<Blob> {
    const res = await authFetch(`${BASE_URL}/reports/${encodeURIComponent(incidentId)}/pdf`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to download PDF report'));
    return res.blob();
  },

  // --- Metrics & Logs ---
  async getMetrics(limit = 60): Promise<{ count: number; data: any[] }> {
    const res = await authFetch(`${BASE_URL}/metrics?limit=${limit}`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load metrics'));
    return res.json();
  },

  async getLogs(limit = 100, statusFilter = 'all'): Promise<{ total: number; status_distribution: Record<string, number>; items: ApacheLog[] }> {
    const res = await authFetch(`${BASE_URL}/logs?limit=${limit}&status_filter=${encodeURIComponent(statusFilter)}`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load logs'));
    return res.json();
  },

  async getMLMetadata(): Promise<any> {
    const res = await authFetch(`${BASE_URL}/ml/metadata`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load ML metadata'));
    return res.json();
  },

  // --- Datasets ---
  async uploadDataset(file: File): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    const res = await authFetch(`${BASE_URL}/datasets/upload`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      throw new Error(await parseErrorDetail(res, 'Upload failed'));
    }
    return res.json();
  },

  async getDatasetsSummary(): Promise<any> {
    const res = await authFetch(`${BASE_URL}/datasets/summary`);
    if (!res.ok) throw new Error(await parseErrorDetail(res, 'Failed to load datasets summary'));
    return res.json();
  }
};


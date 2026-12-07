import { MetricInput } from '../services/api';

export interface ScenarioPreset {
  label: string;
  cause: string;
  metrics: MetricInput;
  complaint: string;
}

export const SIMULATED_PRESETS: Record<string, ScenarioPreset> = {
  db: {
    label: 'Database Bottleneck',
    cause: 'database_bottleneck',
    metrics: {
      active_users: 250,
      response_time_ms: 1450,
      cpu_usage_pct: 48,
      memory_usage_pct: 62,
      db_query_time_ms: 1650,
      network_latency_ms: 28,
      bandwidth_usage_pct: 42,
      error_count: 3,
    },
    complaint: '504 Gateway Timeout while submitting question 15 answer.',
  },
  cpu: {
    label: 'CPU Overload',
    cause: 'cpu_overload',
    metrics: {
      active_users: 580,
      response_time_ms: 1250,
      cpu_usage_pct: 95.5,
      memory_usage_pct: 58,
      db_query_time_ms: 95,
      network_latency_ms: 32,
      bandwidth_usage_pct: 45,
      error_count: 6,
    },
    complaint: 'Exam portal is freezing when flipping through questions.',
  },
  mem: {
    label: 'Memory Pressure',
    cause: 'memory_pressure',
    metrics: {
      active_users: 320,
      response_time_ms: 1100,
      cpu_usage_pct: 52,
      memory_usage_pct: 94.8,
      db_query_time_ms: 110,
      network_latency_ms: 25,
      bandwidth_usage_pct: 40,
      error_count: 4,
    },
    complaint: 'Browser tab crashed with out of memory in Hall B.',
  },
  net: {
    label: 'Network Congestion',
    cause: 'network_congestion',
    metrics: {
      active_users: 220,
      response_time_ms: 1300,
      cpu_usage_pct: 38,
      memory_usage_pct: 54,
      db_query_time_ms: 85,
      network_latency_ms: 480,
      bandwidth_usage_pct: 95,
      error_count: 5,
    },
    complaint: 'Reconnecting websocket banner keeps blinking on screen.',
  },
  app: {
    label: 'Application Failure',
    cause: 'application_failure',
    metrics: {
      active_users: 180,
      response_time_ms: 1400,
      cpu_usage_pct: 42,
      memory_usage_pct: 56,
      db_query_time_ms: 90,
      network_latency_ms: 30,
      bandwidth_usage_pct: 35,
      error_count: 55,
    },
    complaint: 'Internal Server Error 500 when clicking Finish Exam.',
  },
  norm: {
    label: 'Normal Operation',
    cause: 'normal',
    metrics: {
      active_users: 120,
      response_time_ms: 175,
      cpu_usage_pct: 34,
      memory_usage_pct: 48,
      db_query_time_ms: 75,
      network_latency_ms: 22,
      bandwidth_usage_pct: 32,
      error_count: 0,
    },
    complaint: '',
  },
};

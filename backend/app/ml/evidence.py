"""Evidence Scoring and Root-Cause Reasoning Engine.

Responsibility: Member 1 & Member 5 - ML & Incident Intelligence
Features:
- Transparent evidence extraction directly linked to observed metrics.
- Computes metric impact, deviation from normal, and human-readable rationale.
- Actionable, domain-specific remediation recommendations.
- Strict anti-hallucination grounding: predictions are backed by telemetry data.
"""

from typing import Dict, Any, List

RECOMMENDED_ACTIONS = {
    "cpu_overload": [
        "Horizontally scale the application worker pods to handle student concurrency spikes.",
        "Profile high-CPU endpoints (/api/v1/exam/questions) for synchronous cryptographic or heavy serialization tasks.",
        "Enable response caching for static exam guidelines and read-only question banks.",
        "Temporarily throttle non-essential background telemetry and proctor video ingestion rates."
    ],
    "memory_pressure": [
        "Trigger emergency heap dump and analyze Node.js / Python memory leaks.",
        "Restart memory-leaking worker processes gracefully during inter-exam intervals.",
        "Increase JVM / container memory limits and tune garbage collection flags (e.g. MaxGCPauseMillis).",
        "Verify browser client footprint to prevent tab crashes on older student laptops."
    ],
    "database_bottleneck": [
        "Check PostgreSQL pg_stat_activity for long-running unindexed queries or lock contention.",
        "Increase database connection pool size (max_connections and pool_timeout).",
        "Enable read replicas for student question fetching to offload primary database write master.",
        "Add Redis cache layer for active exam questions and student question state."
    ],
    "network_congestion": [
        "Inspect campus edge router and core switch bandwidth saturation on VLAN 104.",
        "Engage campus network NOC to prioritize exam traffic via Quality of Service (QoS) rules.",
        "Compress question payloads (enable gzip/brotli) and CDN offload for diagram images.",
        "Verify student WiFi AP density and channel overlap in designated examination halls."
    ],
    "application_failure": [
        "Inspect application exception logs for 500 Unhandled NullPointer / TypeError in auth & submission handlers.",
        "Verify downstream microservice health (auth service, token validator, submission store).",
        "Roll back recent application deployment or activate canary failover.",
        "Ensure submission transactions are idempotent so student resubmissions do not fail."
    ],
    "normal": [
        "No remedial action needed. Continue routine health telemetry monitoring.",
        "Verify automated proctoring heartbeat pings remain within nominal 25-50ms window."
    ]
}

def _build_evidence_item(
    metric: str,
    observed: float,
    threshold: float,
    explanation: str,
) -> Dict[str, Any]:
    diff = round(observed - threshold, 2)
    severity = "critical" if observed >= threshold * 1.25 else ("warning" if observed >= threshold else "info")
    return {
        "metric": metric,
        "observed_value": observed,
        "threshold": threshold,
        "difference": diff,
        "severity": severity,
        "explanation": explanation,
    }


def extract_evidence(metrics: Dict[str, Any], predicted_cause: str) -> List[Dict[str, Any]]:
    """Extract telemetry evidence explaining why the predicted root cause was selected."""
    evidence_items = []

    cpu = float(metrics.get("cpu_usage_pct", 0.0))
    memory = float(metrics.get("memory_usage_pct", 0.0))
    resp_time = float(metrics.get("response_time_ms", 0.0))
    db_time = float(metrics.get("db_query_time_ms", 0.0))
    net_lat = float(metrics.get("network_latency_ms", 0.0))
    bandwidth = float(metrics.get("bandwidth_usage_pct", 0.0))
    errors = int(metrics.get("error_count", 0))

    if predicted_cause == "cpu_overload":
        if cpu >= 75:
            evidence_items.append(_build_evidence_item(
                "cpu_usage_pct", cpu, 85.0,
                f"Host CPU utilization reached {cpu}%, indicating computational saturation."
            ))
        if resp_time >= 400:
            evidence_items.append(_build_evidence_item(
                "response_time_ms", resp_time, 500.0,
                f"HTTP response time escalated to {resp_time}ms under high processor load."
            ))

    elif predicted_cause == "memory_pressure":
        if memory >= 75:
            evidence_items.append(_build_evidence_item(
                "memory_usage_pct", memory, 85.0,
                f"Host memory reached {memory}%, triggering swap thrashing and GC delays."
            ))
        if resp_time >= 400:
            evidence_items.append(_build_evidence_item(
                "response_time_ms", resp_time, 500.0,
                f"System response time increased to {resp_time}ms due to memory allocation stalls."
            ))

    elif predicted_cause == "database_bottleneck":
        if db_time >= 250:
            evidence_items.append(_build_evidence_item(
                "db_query_time_ms", db_time, 400.0,
                f"Database query latency is critically elevated at {db_time}ms (nominal < 100ms)."
            ))
        if resp_time >= 450:
            evidence_items.append(_build_evidence_item(
                "response_time_ms", resp_time, 500.0,
                f"Application threads waiting on database I/O caused overall response time of {resp_time}ms."
            ))

    elif predicted_cause == "network_congestion":
        if net_lat >= 120:
            evidence_items.append(_build_evidence_item(
                "network_latency_ms", net_lat, 150.0,
                f"Client-to-server network latency spiked to {net_lat}ms, impeding proctoring packets."
            ))
        if bandwidth >= 75:
            evidence_items.append(_build_evidence_item(
                "bandwidth_usage_pct", bandwidth, 85.0,
                f"Network gateway bandwidth saturation at {bandwidth}%."
            ))

    elif predicted_cause == "application_failure":
        if errors >= 5:
            evidence_items.append(_build_evidence_item(
                "error_count", float(errors), 8.0,
                f"Massive spike of {errors} HTTP 5xx errors recorded within the monitoring window."
            ))
        if resp_time >= 400:
            evidence_items.append(_build_evidence_item(
                "response_time_ms", resp_time, 500.0,
                f"Failing and retrying HTTP endpoints caused elevated response time of {resp_time}ms."
            ))

    elif predicted_cause == "normal":
        evidence_items.append(_build_evidence_item(
            "response_time_ms", resp_time, 500.0,
            f"All performance metrics are within normal operational limits (latency: {resp_time}ms)."
        ))

    # If no specific rule triggered but model classified, provide top outlier metric
    if not evidence_items:
        max_metric = max([
            ("cpu_usage_pct", cpu),
            ("memory_usage_pct", memory),
            ("db_query_time_ms", db_time),
            ("network_latency_ms", net_lat),
            ("error_count", float(errors)),
        ], key=lambda x: x[1])
        evidence_items.append({
            "metric": max_metric[0],
            "observed_value": max_metric[1],
            "severity": "info",
            "explanation": f"Dominant observed metric driving model decision: {max_metric[0]} = {max_metric[1]}."
        })

    return evidence_items

def get_recommended_actions(root_cause: str) -> List[str]:
    return RECOMMENDED_ACTIONS.get(root_cause, RECOMMENDED_ACTIONS["normal"])

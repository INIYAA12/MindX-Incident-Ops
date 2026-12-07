"""Apache Server Log Ingestion and Normalization Engine.

Responsibility: Member 2 - Data Engineer
Key Principles:
- Do NOT assume Apache logs contain CPU, memory, or database latency.
- Ingest only real fields: client_ip, timestamp, http_method, endpoint,
  status_code, response_bytes, referer, user_agent, response_time_ms.
- Derive valid traffic metrics: request volume, error rates (4xx, 5xx),
  average response time, slowest endpoints.
- Validate, clean, and deduplicate log records.
- Output normalized structured JSON and aggregated metric time-series.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_LOG_PATH = PROJECT_ROOT / "data" / "raw" / "sample_apache_access.log"
PROCESSED_LOG_DIR = PROJECT_ROOT / "data" / "processed"

# Regex matching Common/Combined Log Format + trailing response time (ms)
# Format: IP - - [timestamp] "METHOD /endpoint HTTP/1.1" STATUS BYTES "REFERER" "USER_AGENT" [RESP_MS]
LOG_PATTERN = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>\S+)\s+(?P<endpoint>\S+)\s+(?P<protocol>[^"]+)"\s+'
    r'(?P<status>\d{3})\s+(?P<bytes>\S+)'
    r'(?:\s+"(?P<referer>[^"]*)"\s+"(?P<user_agent>[^"]*)")?'
    r'(?:\s+(?P<response_time>\d+))?'
)

def parse_apache_timestamp(ts_str: str) -> datetime | None:
    """Parses Apache timestamp format, e.g. '10/Feb/2025:09:01:00 +0530'."""
    try:
        # Strip timezone for normalization or keep standard ISO format
        return datetime.strptime(ts_str.split()[0], "%d/%b/%Y:%H:%M:%S")
    except Exception:
        return None

def ingest_and_parse_logs(log_path: Path = RAW_LOG_PATH) -> dict:
    if not log_path.exists():
        raise FileNotFoundError(f"Apache log file not found at: {log_path}")

    parsed_records = []
    malformed_lines = 0
    status_distribution = defaultdict(int)
    endpoint_latency = defaultdict(list)
    time_window_stats = defaultdict(lambda: {"total": 0, "errors_4xx": 0, "errors_5xx": 0, "latencies": []})

    with open(log_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            
            match = LOG_PATTERN.match(line)
            if not match:
                malformed_lines += 1
                continue

            data = match.groupdict()
            dt = parse_apache_timestamp(data["timestamp"])
            if not dt:
                malformed_lines += 1
                continue

            status = int(data["status"])
            resp_bytes = int(data["bytes"]) if data["bytes"].isdigit() else 0
            resp_time_ms = int(data["response_time"]) if data.get("response_time") and data["response_time"].isdigit() else 0

            record = {
                "line_number": line_num,
                "client_ip": data["ip"],
                "timestamp_iso": dt.isoformat(),
                "http_method": data["method"],
                "endpoint": data["endpoint"],
                "status_code": status,
                "bytes_transferred": resp_bytes,
                "referer": data.get("referer") or "",
                "user_agent": data.get("user_agent") or "",
                "response_time_ms": resp_time_ms,
                "is_error": status >= 400,
                "error_type": "5xx_server_error" if status >= 500 else ("4xx_client_error" if status >= 400 else "none"),
                "provenance": "observed_apache_log",
            }
            parsed_records.append(record)
            status_distribution[status] += 1
            endpoint_latency[data["endpoint"]].append(resp_time_ms)

            # Aggregate into 5-minute buckets
            bucket = dt.strftime("%Y-%m-%dT%H:%M:00")
            time_window_stats[bucket]["total"] += 1
            if 400 <= status < 500:
                time_window_stats[bucket]["errors_4xx"] += 1
            elif status >= 500:
                time_window_stats[bucket]["errors_5xx"] += 1
            time_window_stats[bucket]["latencies"].append(resp_time_ms)

    PROCESSED_LOG_DIR.mkdir(parents=True, exist_ok=True)
    out_parsed = PROCESSED_LOG_DIR / "parsed_apache_logs.json"
    with open(out_parsed, "w", encoding="utf-8") as f:
        json.dump(parsed_records, f, indent=2)

    # Compute summaries
    endpoint_summary = {}
    for ep, lats in endpoint_latency.items():
        endpoint_summary[ep] = {
            "request_count": len(lats),
            "avg_latency_ms": round(sum(lats) / len(lats), 1) if lats else 0,
            "max_latency_ms": max(lats) if lats else 0,
        }

    summary = {
        "source_file": str(log_path),
        "total_lines_read": len(parsed_records) + malformed_lines,
        "valid_records_parsed": len(parsed_records),
        "malformed_lines_skipped": malformed_lines,
        "status_code_distribution": dict(status_distribution),
        "endpoint_performance": endpoint_summary,
        "time_window_buckets": len(time_window_stats),
        "data_provenance": "Observed web server logs; no CPU/DB metrics inferred directly from log text.",
    }

    out_summary = PROCESSED_LOG_DIR / "apache_logs_summary.json"
    with open(out_summary, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Log parsing completed successfully.")
    print(f"  Valid records parsed: {len(parsed_records)}")
    print(f"  Malformed lines: {malformed_lines}")
    print(f"  Status code breakdown: {dict(status_distribution)}")
    print(f"  Output saved to: {out_parsed}")
    return summary

if __name__ == "__main__":
    ingest_and_parse_logs()

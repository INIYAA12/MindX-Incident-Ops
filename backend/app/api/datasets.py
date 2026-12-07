"""Dataset upload, schema validation, and summary endpoints.

Responsibility: Member 2 & Member 3 - Data & Backend Engineering
Safeguards:
- 10MB maximum upload size limit.
- Strict filename sanitization against path traversal.
- CSV extension, UTF-8, and numeric range validation.
"""

import csv
import io
import math
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from backend.app.api.auth import get_current_user, require_roles
from backend.app.core.config import PROJECT_ROOT
from backend.app.ml.preprocessor import RAW_NUMERIC_FEATURES
from backend.app.schemas.auth import UserProfile
from backend.app.services.analysis_engine import analysis_engine

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])

UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
PERCENTAGE_COLS = {"cpu_usage_pct", "memory_usage_pct", "bandwidth_usage_pct"}


def _sanitize_csv_filename(raw_name: str | None) -> str:
    if not raw_name:
        raise HTTPException(status_code=400, detail="Uploaded file must have a valid filename.")
    if "/" in raw_name or "\\" in raw_name or ".." in raw_name:
        raise HTTPException(status_code=400, detail="Invalid filename path characters.")
    safe_name = Path(raw_name).name
    if not safe_name or safe_name in (".", "..") or not safe_name.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only valid .csv filenames are accepted.")
    resolved = (UPLOAD_DIR / safe_name).resolve()
    if resolved.parent != UPLOAD_DIR.resolve():
        raise HTTPException(status_code=400, detail="Invalid upload destination path.")
    return safe_name


def _parse_metric_cell(col: str, raw_val: str | None) -> float:
    if raw_val is None:
        return 0.0
    text = raw_val.strip()
    if text == "" or text.lower() in ("null", "none", "nan", "n/a"):
        return 0.0
    val = float(text)
    if not math.isfinite(val) or val < 0:
        raise ValueError(f"Invalid negative or non-finite value for {col}")
    if col in PERCENTAGE_COLS and val > 100.0:
        raise ValueError(f"Percentage value out of range for {col}: {val}")
    return val


@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    _user: UserProfile = Depends(require_roles("Lead SRE")),
):
    safe_name = _sanitize_csv_filename(file.filename)

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File size exceeds maximum 10MB limit.")

    try:
        decoded = contents.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV file must be UTF-8 encoded.")

    reader = csv.DictReader(io.StringIO(decoded))
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty or missing header.")

    # Normalize header whitespace and validate required columns
    reader.fieldnames = [f.strip() for f in reader.fieldnames]
    missing_cols = set(RAW_NUMERIC_FEATURES) - set(reader.fieldnames)

    # Save file safely inside UPLOAD_DIR
    save_path = UPLOAD_DIR / safe_name
    with open(save_path, "wb") as f:
        f.write(contents)

    valid_rows = 0
    malformed_rows = 0
    anomalies_detected = 0
    sample_records = []

    for row in reader:
        try:
            metric_data = {col: _parse_metric_cell(col, row.get(col)) for col in RAW_NUMERIC_FEATURES}
            valid_rows += 1
            if len(sample_records) < 5:
                res = analysis_engine.analyze_incident(
                    metrics=metric_data,
                    timestamp=row.get("timestamp"),
                    provenance=f"uploaded_{safe_name}"
                )
                if res["anomaly_detected"]:
                    anomalies_detected += 1
                sample_records.append(res)
        except Exception:
            malformed_rows += 1

    return {
        "status": "success",
        "filename": safe_name,
        "filesize_bytes": len(contents),
        "total_rows_parsed": valid_rows + malformed_rows,
        "valid_rows": valid_rows,
        "malformed_rows": malformed_rows,
        "anomalies_in_sample": anomalies_detected,
        "missing_columns_detected": sorted(missing_cols),
        "schema_status": "compatible" if not missing_cols else "partial_match",
        "sample_analyzed": sample_records,
        "message": f"Successfully processed {valid_rows} rows from {safe_name}."
    }

@router.get("/summary")
def get_datasets_summary(_user: UserProfile = Depends(get_current_user)):
    data_dir = PROJECT_ROOT / "data"
    summary = {}
    for sub in ["raw", "synthetic", "processed", "uploads"]:
        p = data_dir / sub
        files = []
        if p.exists():
            for f in p.glob("*.*"):
                files.append({
                    "name": f.name,
                    "size_kb": round(f.stat().st_size / 1024, 1),
                    "last_modified": f.stat().st_mtime
                })
        summary[sub] = files
    return summary

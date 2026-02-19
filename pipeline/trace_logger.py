"""
Trace logger: saves full moderation trace to JSON file and SQLite.
"""

import json
import os
from typing import Any

import config
from database import insert_stage_log


def save_trace(upload_id: int, trace: dict[str, Any]) -> str | None:
    """
    Save trace JSON to disk (if TRACE_SAVE_JSON=True) and
    insert each stage into SQLite stage_logs.
    Returns path to saved JSON file, or None if not saved.
    """
    # Save each stage to DB
    for stage in trace.get("stages", []):
        insert_stage_log(
            upload_id=upload_id,
            stage=stage.get("stage", "unknown"),
            decision=stage.get("decision") or stage.get("final_status") or stage.get("status", ""),
            details=json.dumps(stage),
        )

    # Save JSON file
    if not config.TRACE_SAVE_JSON:
        return None

    trace_path = os.path.join(config.TRACE_DIR, f"upload_{upload_id}.json")
    try:
        with open(trace_path, "w", encoding="utf-8") as f:
            json.dump(trace, f, indent=2, default=str)
        print(f"[Trace] Saved trace to {trace_path}")
        return trace_path
    except Exception as e:
        print(f"[Trace] Failed to save trace JSON: {e}")
        return None

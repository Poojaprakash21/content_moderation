"""
Pipeline controller: orchestrates the full moderation pipeline.
Handles text, image, and video inputs end-to-end.
"""

import os
import time
import shutil
from typing import Any

import config
from database import insert_upload, insert_moderation_result
from pipeline.decision_engine import run_decision_engine
from pipeline.trace_logger import save_trace


from pipeline.rule_engine_db import engine as rule_engine


def moderate_text(text: str) -> dict[str, Any]:
    """Run full moderation pipeline on text input."""
    # Store in DB
    upload_id = insert_upload(upload_type="text", text_content=text)

    trace = {
        "upload_id": upload_id,
        "type": "text",
        "input_preview": text[:100],
        "stages": [],
    }

    # Stage 1: Rule-based moderation (Single Source of Truth)
    rule_result = _timed_stage(rule_engine.run, text)
    trace["stages"].append(rule_result)

    # Stage 2: AI moderation (Centralized Gating)
    ai_result = _run_gated_ai(rule_result, "text", text)
    trace["stages"].append(ai_result)

    # Stage 3: Decision engine
    decision = run_decision_engine(rule_result, ai_result)
    trace["stages"].append(decision)

    return _finalize(upload_id, trace, decision, "text")


def moderate_image(file_path: str) -> dict[str, Any]:
    """Run full moderation pipeline on an image file."""
    upload_id = insert_upload(upload_type="image", content_path=file_path)

    trace = {
        "upload_id": upload_id,
        "type": "image",
        "file": os.path.basename(file_path),
        "stages": [],
    }

    # Stage 1: Rule-based (Deterministic checks)
    rule_result = _timed_stage(rule_engine.run_image, file_path)
    trace["stages"].append(rule_result)

    # Stage 2: AI (Centralized Gating)
    ai_result = _run_gated_ai(rule_result, "image", file_path)
    trace["stages"].append(ai_result)

    # Stage 3: Decision
    decision = run_decision_engine(rule_result, ai_result)
    trace["stages"].append(decision)

    return _finalize(upload_id, trace, decision, "image")


def moderate_video(file_path: str) -> dict[str, Any]:
    """Run full moderation pipeline on a video file."""
    upload_id = insert_upload(upload_type="video", content_path=file_path)

    trace = {
        "upload_id": upload_id,
        "type": "video",
        "file": os.path.basename(file_path),
        "stages": [],
    }

    # Stage 1: Rule-based (Sampled frame checks)
    rule_result = _timed_stage(rule_engine.run_video, file_path)
    trace["stages"].append(rule_result)

    # Stage 2: AI (Centralized Gating)
    ai_result = _run_gated_ai(rule_result, "video", file_path)
    trace["stages"].append(ai_result)

    # Stage 3: Decision
    decision = run_decision_engine(rule_result, ai_result)
    trace["stages"].append(decision)

    return _finalize(upload_id, trace, decision, "video")


def _run_gated_ai(rule_result: dict, mode: str, input_val: str) -> dict:
    """Centralized AI gating logic."""
    rule_conf = rule_result.get("rule_confidence", "low")
    severe_override = rule_result.get("severe", False)
    
    should_run_ai = False
    skipped_reason = None

    if not config.AI_ENABLED:
        skipped_reason = "AI globally disabled"
    elif rule_conf == "high" or severe_override:
        skipped_reason = "rule_confidence_high"
    elif rule_conf == "low":
        skipped_reason = "rule_confidence_low"
    elif rule_conf == "medium":
        should_run_ai = True
    
    if should_run_ai:
        if mode == "text":
            from text.text_ai import run_text_ai as ai_fn
        elif mode == "image":
            from image.image_ai import run_image_ai as ai_fn
        else:
            from video.video_ai import run_video_ai as ai_fn
            
        ai_res = _timed_stage(ai_fn, input_val)
        if ai_res.get("status") == "error":
             print(f"[Controller] AI Error for {mode}: {ai_res.get('reason')}")
        return ai_res
    else:
        return {
            "stage": "ai_moderation", 
            "status": "skipped", 
            "ai_skipped_reason": skipped_reason or f"Unknown confidence: {rule_conf}"
        }


def _timed_stage(fn, *args) -> dict[str, Any]:
    """Run a stage function with a timeout and ensure duration_ms is set."""
    t0 = time.time()
    result = None
    try:
        # Note: True timeouts in Python require threading/multiprocessing or async.
        # For this refactor, we'll use a simple try-except and time check.
        # In a real production system, this would be an async wait with timeout.
        import multiprocessing
        
        # Since uvicorn is running, we should be careful with multiprocessing.
        # We'll use a pragmatic approach: run the function and check elapsed time.
        # Real timeouts are better handled at the API client level (groq, httpx).
        result = fn(*args)
        
    except Exception as e:
        result = {
            "stage": "unknown",
            "status": "error",
            "reason": str(e),
        }
    
    elapsed = int((time.time() - t0) * 1000)
    
    # If the function took too long, mark as error for fallback
    if elapsed > (config.AI_TIMEOUT_SECONDS * 1000):
        result = {
            "stage": "ai_moderation",
            "status": "error",
            "reason": f"Timeout after {config.AI_TIMEOUT_SECONDS}s",
        }

    if not result:
        result = {"status": "error", "reason": "No result from stage"}

    if "duration_ms" not in result:
        result["duration_ms"] = elapsed
    return result


def _finalize(
    upload_id: int,
    trace: dict[str, Any],
    decision: dict[str, Any],
    upload_type: str,
) -> dict[str, Any]:
    """Persist results and return API response."""
    final_status = decision.get("final_status", "review")
    confidence = decision.get("confidence", 0.0)
    decision_source = decision.get("decision_source", "rule")
    used_ai = decision.get("used_ai", False)
    reasons = decision.get("reasons", [])
    
    rule_flag = decision.get("rule_flag", False)
    ai_flag = decision.get("ai_flag", False)

    timestamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())

    insert_moderation_result(
        upload_id=upload_id,
        rule_flag=rule_flag,
        ai_flag=ai_flag,
        final_status=final_status,
        confidence=confidence,
    )

    trace_file = save_trace(upload_id, trace)

    return {
        "upload_id": upload_id,
        "type": upload_type,
        "final_status": final_status,
        "confidence": confidence,
        "decision_source": decision_source,
        "timestamp": timestamp,
        "reasons": reasons,
        "used_ai": used_ai,
        "rule_flag": rule_flag,
        "ai_flag": ai_flag,
        "trace_file": trace_file,
    }

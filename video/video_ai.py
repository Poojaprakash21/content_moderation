"""
AI-based video moderation.
Extracts frames and applies image AI to each, then aggregates results.
"""

import time
from typing import Any

import config
from video.frame_extractor import extract_frames
from image.image_ai import run_image_ai


def run_video_ai(video_path: str) -> dict[str, Any]:
    """
    Run AI moderation on video by analyzing extracted frames.
    Returns aggregated stage result with unsafe frame percentage.
    """
    if not config.AI_ENABLED:
        return {"stage": "ai_moderation", "status": "skipped", "reason": "AI_ENABLED=False"}

    t0 = time.time()
    frames = extract_frames(video_path)

    if not frames:
        return {
            "stage": "ai_moderation",
            "status": "skipped",
            "reason": "No frames could be extracted from video",
        }

    unsafe_frames = 0
    total_confidence = 0.0
    frame_results = []

    for frame_path in frames:
        result = run_image_ai(frame_path)
        if result.get("status") == "skipped":
            continue

        is_unsafe = result.get("decision") == "unsafe"
        conf = result.get("confidence", 0.0)

        frame_results.append({
            "frame": frame_path,
            "decision": result.get("decision", "safe"),
            "confidence": conf,
        })

        if is_unsafe:
            unsafe_frames += 1
            total_confidence += conf

    duration_ms = int((time.time() - t0) * 1000)

    if not frame_results:
        return {
            "stage": "ai_moderation",
            "status": "skipped",
            "reason": "All frame AI checks failed",
        }

    unsafe_ratio = unsafe_frames / len(frame_results) if frame_results else 0.0
    avg_confidence = (total_confidence / unsafe_frames) if unsafe_frames > 0 else 0.0

    # Aggregate decision: unsafe if ratio exceeds threshold (Step 4)
    is_unsafe = unsafe_ratio > config.VIDEO_UNSAFE_THRESHOLD
    
    # Final confidence: if unsafe, use avg confidence of unsafe events
    # If safe, confidence is high if ratio is low
    final_confidence = round(avg_confidence if is_unsafe else (1.0 - unsafe_ratio), 4)

    return {
        "stage": "ai_moderation",
        "model_used": "image_ai_per_frame",
        "decision": "unsafe" if is_unsafe else "safe",
        "confidence": final_confidence,
        "unsafe_probability": round(unsafe_ratio, 4), # Ratio as probability (Step 4)
        "frame_count": len(frame_results),
        "unsafe_frames": unsafe_frames,
        "unsafe_ratio": round(unsafe_ratio, 4),
        "duration_ms": duration_ms,
    }

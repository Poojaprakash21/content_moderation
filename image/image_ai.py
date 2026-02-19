"""
AI-based image moderation.
Uses HuggingFace NSFW classifier and YOLOv8 for object detection.
"""

import time
from typing import Any

import config


def run_image_ai(image_path: str) -> dict[str, Any]:
    """
    Run AI moderation on an image.
    Returns stage result with normalized confidence (0-1).
    """
    if not config.AI_ENABLED:
        return {"stage": "ai_moderation", "status": "skipped", "reason": "AI_ENABLED=False"}

    results = []

    # Run NSFW classifier
    nsfw_result = _run_nsfw_classifier(image_path)
    if nsfw_result:
        results.append(nsfw_result)

    # Run Violence detector
    violence_result = _run_violence_classifier(image_path)
    if violence_result:
        results.append(violence_result)

    # Run YOLO object detection
    yolo_result = _run_yolo(image_path)
    if yolo_result:
        results.append(yolo_result)

    if not results:
        return {
            "stage": "ai_moderation",
            "status": "skipped",
            "reason": "All image AI models failed or unavailable",
        }

    # Aggregate scores
    # Unsafe if ANY exceed thresholds
    any_unsafe = any(r.get("decision") == "unsafe" for r in results)
    max_confidence = max(r.get("confidence", 0.0) for r in results)
    
    # Specific scores for industry standards
    nsfw_score = nsfw_result.get("confidence", 0.0) if nsfw_result and nsfw_result.get("decision") == "unsafe" else 0.0
    violence_score = violence_result.get("confidence", 0.0) if violence_result and violence_result.get("decision") == "unsafe" else 0.0
    weapon_detected = yolo_result.get("decision") == "unsafe" if yolo_result else False

    return {
        "stage": "ai_moderation",
        "models": results,
        "decision": "unsafe" if any_unsafe else "safe",
        "confidence": round(max_confidence, 4),
        "unsafe_probability": round(max_confidence, 4),
        "nsfw_score": nsfw_score,
        "violence_score": violence_score,
        "weapon_detected": weapon_detected,
        "duration_ms": sum(r.get("duration_ms", 0) for r in results),
    }


def _run_nsfw_classifier(image_path: str) -> dict[str, Any] | None:
    """HuggingFace NSFW image detection."""
    try:
        from transformers import pipeline
        from PIL import Image

        t0 = time.time()
        classifier = pipeline(
            "image-classification",
            model=config.HUGGINGFACE_MODEL_IMAGE,
            token=config.HF_TOKEN if config.HF_TOKEN else None,
            device="cpu", # Ensure we run on CPU as requested
        )
        img = Image.open(image_path).convert("RGB")
        results = classifier(img)
        duration_ms = int((time.time() - t0) * 1000)

        if not results:
            return None

        # Falconsai model labels: "nsfw" / "normal"
        top = max(results, key=lambda x: x["score"])
        label = top["label"].lower()
        score = float(top["score"])

        is_nsfw = "nsfw" in label
        confidence = score if is_nsfw else (1.0 - score)

        return {
            "model": config.HUGGINGFACE_MODEL_IMAGE,
            "decision": "unsafe" if is_nsfw else "safe",
            "confidence": round(confidence, 4),
            "label": label,
            "duration_ms": duration_ms,
        }

    except Exception as e:
        print(f"[ImageAI] NSFW classifier failed: {e}")
        return None


def _run_violence_classifier(image_path: str) -> dict[str, Any] | None:
    """HuggingFace Violence detector."""
    try:
        from transformers import pipeline
        from PIL import Image

        t0 = time.time()
        classifier = pipeline(
            "image-classification",
            model=config.HUGGINGFACE_MODEL_VIOLENCE,
            token=config.HF_TOKEN if config.HF_TOKEN else None,
            device="cpu",
        )
        img = Image.open(image_path).convert("RGB")
        results = classifier(img)
        duration_ms = int((time.time() - t0) * 1000)

        if not results:
            return None

        # cardiffsnt model labels: "non-violent" / "violent" (usually)
        # We check for 'violent' in the top label
        top = max(results, key=lambda x: x["score"])
        label = top["label"].lower()
        score = float(top["score"])

        is_violent = "violent" in label and "non" not in label
        confidence = score if is_violent else (1.0 - score)

        return {
            "model": config.HUGGINGFACE_MODEL_VIOLENCE,
            "decision": "unsafe" if is_violent else "safe",
            "confidence": round(confidence, 4),
            "label": label,
            "duration_ms": duration_ms,
        }

    except Exception as e:
        print(f"[ImageAI] Violence classifier failed: {e}")
        return None


def _run_yolo(image_path: str) -> dict[str, Any] | None:
    """YOLOv8 object detection for weapons/violence."""
    DANGEROUS_CLASSES = {
        "knife", "scissors", "gun", "pistol", "rifle",
        "weapon", "sword", "axe", "grenade", "bomb",
        "firearm", "handgun", "shotgun",
    }

    try:
        from ultralytics import YOLO

        t0 = time.time()
        model = YOLO(config.YOLO_MODEL)
        results = model(image_path, verbose=False)
        duration_ms = int((time.time() - t0) * 1000)

        detected_classes = []
        dangerous_detected = []
        max_conf = 0.0

        for result in results:
            if result.boxes is not None:
                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    cls_name = model.names[cls_id].lower()
                    conf = float(box.conf[0])
                    detected_classes.append({"class": cls_name, "confidence": round(conf, 4)})
                    if cls_name in DANGEROUS_CLASSES:
                        dangerous_detected.append(cls_name)
                        max_conf = max(max_conf, conf)

        is_dangerous = len(dangerous_detected) > 0

        return {
            "model": f"yolov8/{config.YOLO_MODEL}",
            "decision": "unsafe" if is_dangerous else "safe",
            "confidence": round(max_conf, 4) if is_dangerous else 0.0,
            "detected_classes": detected_classes[:10],
            "dangerous_objects": dangerous_detected,
            "duration_ms": duration_ms,
        }

    except Exception as e:
        print(f"[ImageAI] YOLO failed: {e}")
        return None

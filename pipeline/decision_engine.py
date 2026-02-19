"""
Decision engine: merges rule-based and AI moderation outputs
to produce a final moderation status.
"""

import time
from typing import Any

import config


def run_decision_engine(
    rule_result: dict[str, Any],
    ai_result: dict[str, Any] | None,
) -> dict[str, Any]:
    """
    Merge rule + AI outputs and determine final moderation status.
    Prioritize rules for deterministic rejection.
    Handle AI results with probabilistic margins.
    """
    t0 = time.time()

    rule_flagged = rule_result.get("decision") == "flagged"
    rule_severe = rule_result.get("severe", False)
    rule_conf_level = rule_result.get("rule_confidence", "low")
    rule_score = rule_result.get("rule_score", 0.0)

    ai_skipped = (ai_result is None) or (ai_result.get("status") == "skipped")
    ai_error = (ai_result is not None) and (ai_result.get("status") == "error")
    
    ai_unsafe = (not ai_skipped and not ai_error) and (ai_result.get("decision") == "unsafe")
    ai_confidence = ai_result.get("confidence", 0.0) if (ai_result and not ai_skipped and not ai_error) else 0.0
    
    used_ai = not ai_skipped and not ai_error

    # Determine decision source
    if ai_error:
        decision_source = "rules_fallback"
    elif used_ai and (rule_flagged or rule_conf_level != "low"):
        decision_source = "hybrid"
    elif used_ai:
        decision_source = "ai"
    else:
        decision_source = "rules"

    # Enterprise Decision Logic
    # 1. PRIORITY: Severe Rule Override
    if rule_severe or rule_score >= config.RULE_THRESHOLD_HIGH:
        final_status = "rejected"
        confidence = rule_score
        reasons = _build_reasons_list(rule_result, ai_result, "Deterministic rule violation")

    # 2. AI Fallback: If AI errored and rules didn't reject, send for review
    elif ai_error:
        final_status = "review"
        confidence = rule_score
        reasons = _build_reasons_list(rule_result, ai_result, f"AI Error: {ai_result.get('reason')}")

    # 3. AI Logic with Probabilistic Margins
    elif used_ai:
        # Check against high threshold + margin
        if ai_unsafe and ai_confidence >= (config.AI_CONFIDENCE_REVIEW_HIGH + config.AI_CONFIDENCE_MARGIN):
            final_status = "rejected"
            confidence = ai_confidence
            reasons = _build_reasons_list(rule_result, ai_result, "AI High Confidence Rejection")
        
        # Check for review zone (including probabilistic buffer)
        elif ai_unsafe or (ai_confidence >= config.AI_CONFIDENCE_REVIEW_LOW):
            final_status = "review"
            confidence = ai_confidence
            reasons = _build_reasons_list(rule_result, ai_result, "AI Potential Violation")
        
        # Else approve
        else:
            final_status = "approved"
            confidence = 1.0 - ai_confidence
            reasons = ["No violations detected"]

    # 4. Rules-only Approve (AI Skipped)
    else:
        if rule_flagged:
            final_status = "review" # Rules flagged but not severe/high
            confidence = rule_score
            reasons = _build_reasons_list(rule_result, ai_result, "Rule flagged for review")
        else:
            final_status = "approved"
            confidence = 1.0 - rule_score
            reasons = ["No violations detected"]

    # Clamp confidence
    confidence = round(max(0.0, min(1.0, confidence)), 4)
    duration_ms = int((time.time() - t0) * 1000)

    return {
        "stage": "decision_engine",
        "final_status": final_status,
        "decision_source": decision_source,
        "confidence": confidence,
        "reasons": reasons,
        "used_ai": used_ai,
        "rule_flag": rule_flagged,
        "ai_flag": ai_unsafe,
        "duration_ms": duration_ms,
    }


def _build_reasons_list(
    rule_result: dict,
    ai_result: dict | None,
    prefix: str,
) -> list[str]:
    reasons = []
    
    flags = rule_result.get("flags", [])
    if flags:
        for f in flags:
            rule_name = f.get("rule", "unknown")
            term = f.get("term")
            category = f.get("category")
            if term and category:
                reasons.append(f"Rule [{category}]: {term}")
            else:
                reasons.append(f"Rule: {rule_name}")

    if ai_result and ai_result.get("status") != "skipped":
        model = ai_result.get("model_used", "AI")
        ai_decision = ai_result.get("decision", "unknown")
        reasons.append(f"{model} -> {ai_decision}")
        
        # Add specific scores if available
        for key in ["nsfw_score", "violence_score", "weapon_detected"]:
            if ai_result.get(key):
                reasons.append(f"{key}: {ai_result[key]}")

    if not reasons:
        reasons.append(prefix)
        
    return reasons

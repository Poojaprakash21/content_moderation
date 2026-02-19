"""
AI-based text moderation.
Primary: Groq LLM (if USE_GROQ=True and key available)
Fallback: HuggingFace toxic-bert classifier
"""

import time
from typing import Any

import config


def run_text_ai(text: str) -> dict[str, Any]:
    """
    Run AI moderation on text.
    Returns stage result with normalized confidence (0-1).
    """
    if not config.AI_ENABLED:
        return {"stage": "ai_moderation", "status": "skipped", "reason": "AI_ENABLED=False"}

    if config.USE_GROQ and config.GROQ_API_KEY:
        result = _run_groq(text)
        if result is not None:
            return result

    # Fallback to HuggingFace
    if config.HF_TOKEN:
        result = _run_huggingface(text)
        if result is not None:
            return result

    return {
        "stage": "ai_moderation",
        "status": "skipped",
        "reason": "No AI token available or all models failed",
    }


def _run_groq(text: str) -> dict[str, Any] | None:
    """Use Groq LLM to classify text toxicity."""
    try:
        from groq import Groq

        t0 = time.time()
        client = Groq(api_key=config.GROQ_API_KEY)

        prompt = f"""You are a content moderation AI. Analyze the following text and determine if it is toxic, harmful, or safe.

Text: "{text}"

Respond ONLY with a JSON object in this exact format (no markdown, no explanation):
{{"label": "toxic" or "safe", "confidence": 0.0-1.0, "reason": "brief reason"}}"""

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=100,
        )

        duration_ms = int((time.time() - t0) * 1000)
        raw = response.choices[0].message.content.strip()

        # Parse JSON response
        import json
        # Strip markdown code blocks if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw.strip())

        label = data.get("label", "safe").lower()
        confidence = float(data.get("confidence", 0.5))
        confidence = max(0.0, min(1.0, confidence))  # clamp to [0,1]

        return {
            "stage": "ai_moderation",
            "model_used": "groq/llama-3.1-8b-instant",
            "decision": "unsafe" if label == "toxic" else "safe",
            "confidence": confidence,
            "reason": data.get("reason", ""),
            "duration_ms": duration_ms,
        }

    except Exception as e:
        print(f"[TextAI] Groq failed: {e}")
        return None


def _run_huggingface(text: str) -> dict[str, Any] | None:
    """Use HuggingFace toxic-bert classifier."""
    try:
        from transformers import pipeline

        t0 = time.time()
        classifier = pipeline(
            "text-classification",
            model=config.HUGGINGFACE_MODEL_TEXT,
            token=config.HF_TOKEN,
            truncation=True,
            max_length=512,
        )
        results = classifier(text[:512])
        duration_ms = int((time.time() - t0) * 1000)

        if not results:
            return None

        top = results[0]
        label = top["label"].lower()
        score = float(top["score"])

        # toxic-bert labels: "toxic" / "non-toxic"
        is_unsafe = "toxic" in label and "non" not in label
        confidence = score if is_unsafe else (1.0 - score)

        return {
            "stage": "ai_moderation",
            "model_used": config.HUGGINGFACE_MODEL_TEXT,
            "decision": "unsafe" if is_unsafe else "safe",
            "confidence": round(confidence, 4),
            "duration_ms": duration_ms,
        }

    except Exception as e:
        print(f"[TextAI] HuggingFace failed: {e}")
        return None

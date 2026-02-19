"""
Central configuration for the content moderation system.
All secrets are loaded from .env — never hardcoded.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ─── API Keys ────────────────────────────────────────────────────────────────
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
HF_TOKEN: str = os.getenv("HF_TOKEN", "")

# ─── Feature Flags ───────────────────────────────────────────────────────────
AI_ENABLED: bool = True          # Toggle AI moderation on/off
USE_GROQ: bool = True            # Use Groq for text AI (fallback to HF if False)
TRACE_SAVE_JSON: bool = True     # Save trace JSON files to disk

# ─── Model Names ─────────────────────────────────────────────────────────────
HUGGINGFACE_MODEL_TEXT: str = "unitary/toxic-bert"
HUGGINGFACE_MODEL_IMAGE: str = "Falconsai/nsfw_image_detection"
HUGGINGFACE_MODEL_VIOLENCE: str = "cardiffsnt/vit-base-violence-detection"
YOLO_MODEL: str = "yolov8n.pt"  # Downloads automatically on first run

# ─── Paths ───────────────────────────────────────────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
DB_PATH: str = os.path.join(BASE_DIR, "moderation.db")
UPLOAD_DIR: str = os.path.join(BASE_DIR, "uploads")
TRACE_DIR: str = os.path.join(BASE_DIR, "traces")

# ─── Video Settings ───────────────────────────────────────────────────────────
MAX_VIDEO_FRAMES: int = 20       # Max frames to sample per video
VIDEO_FRAME_RATE: int = 1        # Capture 1 frame per second

# ─── AI Pipeline Settings ────────────────────────────────────────────────────
AI_RUN_ON_LOW_CONFIDENCE: bool = True  # Run AI even if rules are clean (safety check)

# ─── Decision Engine Thresholds ──────────────────────────────────────────────
RULE_THRESHOLD_HIGH: float = 0.9    # Deterministic reject
RULE_THRESHOLD_MEDIUM: float = 0.5  # Suspicious, trigger AI
AI_CONFIDENCE_REVIEW_LOW: float = 0.4
AI_CONFIDENCE_REVIEW_HIGH: float = 0.7
AI_CONFIDENCE_MARGIN: float = 0.1   # Probabilistic buffer
VIDEO_UNSAFE_THRESHOLD: float = 0.2  # Reject if >20% frames are unsafe
AI_TIMEOUT_SECONDS: int = 15        # Timeout for AI inference calls

# ─── Ensure directories exist ────────────────────────────────────────────────
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(TRACE_DIR, exist_ok=True)

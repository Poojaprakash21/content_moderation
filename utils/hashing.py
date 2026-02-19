"""
Perceptual hashing utilities for image deduplication and banned hash detection.
"""

import json
import os
from typing import Optional

import imagehash
from PIL import Image


def compute_phash(image_path: str) -> Optional[str]:
    """Compute perceptual hash (pHash) of an image."""
    try:
        img = Image.open(image_path).convert("RGB")
        return str(imagehash.phash(img))
    except Exception as e:
        print(f"[Hashing] Failed to compute pHash for {image_path}: {e}")
        return None


def compute_dhash(image_path: str) -> Optional[str]:
    """Compute difference hash (dHash) of an image."""
    try:
        img = Image.open(image_path).convert("RGB")
        return str(imagehash.dhash(img))
    except Exception as e:
        print(f"[Hashing] Failed to compute dHash for {image_path}: {e}")
        return None


def load_banned_hashes() -> list:
    """Load banned hashes from the moderation database."""
    from database import get_connection
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT term FROM moderation_terms WHERE category = 'banned_hash' AND active = 1")
        hashes = [row[0] for row in cursor.fetchall()]
        conn.close()
        return hashes
    except Exception as e:
        print(f"[Hashing] Failed to load banned hashes from DB: {e}")
        return []


def is_banned_hash(image_path: str, threshold: int = 10) -> tuple[bool, Optional[str]]:
    """
    Check if image hash matches any banned hash within Hamming distance threshold.
    Returns (is_banned, matched_hash).
    """
    banned = load_banned_hashes()
    if not banned:
        return False, None

    current_hash = compute_phash(image_path)
    if current_hash is None:
        return False, None

    try:
        current = imagehash.hex_to_hash(current_hash)
        for bh in banned:
            banned_hash = imagehash.hex_to_hash(bh)
            distance = current - banned_hash
            if distance <= threshold:
                return True, bh
    except Exception as e:
        print(f"[Hashing] Hash comparison error: {e}")

    return False, None

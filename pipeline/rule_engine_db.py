import sqlite3
import re
import time
import os
from typing import Any, List, Set, Dict
from PIL import Image
from PIL.ExifTags import TAGS
from database import get_connection
from utils.hashing import is_banned_hash
from video.frame_extractor import extract_frames
import config

class DatabaseRuleEngine:
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}
        # Normalization map
        self._norm_map = str.maketrans("10@!$3", "ioaist")
    
    def normalize(self, text: str) -> str:
        """Normalize text for consistent lookup (lowercase + char replacement)."""
        return text.lower().translate(self._norm_map)

    def _query_db(self, normalized_tokens: Set[str]) -> List[Dict[str, Any]]:
        """Query DB using FTS5 for matches."""
        if not normalized_tokens:
            return []
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Use FTS5 for fast lookup of exact tokens
        # We use OR to check any of the tokens
        query_str = " OR ".join(f'"{token}"' for token in normalized_tokens)
        
        try:
            cursor.execute("""
                SELECT t.term, t.category, t.severity 
                FROM moderation_terms t
                JOIN moderation_terms_fts f ON t.id = f.rowid
                WHERE f.term MATCH ? AND t.active = 1
            """, (query_str,))
            matches = [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"[RuleEngine] DB Error: {e}")
            raise RuntimeError("Moderation database is unavailable.") from e
        finally:
            conn.close()
        
        return matches

    def run(self, text: str) -> Dict[str, Any]:
        """
        Run the rule engine on the given text.
        Returns: {rule_score, rule_confidence, flags, severe}
        """
        t0 = time.time()
        normalized_text = self.normalize(text)
        # Extract alphanumeric tokens
        tokens = set(re.findall(r"\b\w+\b", normalized_text))
        
        # Check cache first for individual tokens
        uncached_tokens = {t for t in tokens if t not in self._cache}
        
        if uncached_tokens:
            db_matches = self._query_db(uncached_tokens)
            # Update cache with positive matches
            match_terms = {m["term"] for m in db_matches}
            for m in db_matches:
                self._cache[m["term"]] = m
            # Mark other uncached tokens as Negative (None)
            for t in uncached_tokens:
                if t not in match_terms:
                    self._cache[t] = None

        # Build flags from matches
        flags = []
        for token in tokens:
            match = self._cache.get(token)
            if match:
                flags.append({
                    "rule": "db_match",
                    "term": match["term"],
                    "category": match["category"],
                    "severity": match["severity"]
                })

        # Calculate score and confidence
        has_severe = any(f["severity"] == "high" for f in flags)
        has_medium = any(f["severity"] == "medium" for f in flags)
        
        if has_severe:
            rule_score = 0.95
            rule_confidence = "high"
        elif has_medium:
            rule_score = 0.6
            rule_confidence = "medium"
        elif flags:
            rule_score = 0.3
            rule_confidence = "low"
        else:
            rule_score = 0.0
            rule_confidence = "low"

        duration_ms = int((time.time() - t0) * 1000)

        return {
            "stage": "rule_moderation",
            "flags": flags,
            "decision": "flagged" if flags else "clean",
            "rule_score": rule_score,
            "rule_confidence": rule_confidence,
            "severe": has_severe,
            "duration_ms": duration_ms
        }

    def run_image(self, image_path: str) -> Dict[str, Any]:
        """Run rule-based checks on an image (hash, metadata)."""
        t0 = time.time()
        flags = []
        
        if not os.path.exists(image_path):
             raise FileNotFoundError(f"Image not found: {image_path}")

        # 1. Banned hash check
        banned, matched_hash = is_banned_hash(image_path)
        if banned:
            flags.append({
                "rule": "banned_hash",
                "term": matched_hash,
                "category": "legal/safety",
                "severity": "high"
            })

        # 2. Metadata scan
        try:
            img = Image.open(image_path)
            exif_data = img._getexif() if hasattr(img, "_getexif") else None
            if exif_data:
                exif = {TAGS.get(k, k): v for k, v in exif_data.items()}
                if "GPSInfo" in exif:
                    flags.append({
                        "rule": "privacy_metadata",
                        "category": "privacy",
                        "severity": "low"
                    })
        except Exception as e:
            print(f"[RuleEngine] Image error: {e}")

        # Finalize
        return self._evaluate_flags(flags, t0)

    def run_video(self, video_path: str) -> Dict[str, Any]:
        """Run rule-based checks on a video (sampled frames)."""
        t0 = time.time()
        frames = extract_frames(video_path)
        all_flags = []
        
        if not frames:
            return self._evaluate_flags([{"rule": "empty_video", "category": "technical", "severity": "medium"}], t0)

        for frame_path in frames[:5]: # Sample 5 frames for speed in rule engine
            img_result = self.run_image(frame_path)
            if img_result["flags"]:
                all_flags.extend(img_result["flags"])

        return self._evaluate_flags(all_flags, t0)

    def _evaluate_flags(self, flags: List[Dict[str, Any]], t0: float) -> Dict[str, Any]:
        has_severe = any(f["severity"] == "high" for f in flags)
        has_medium = any(f["severity"] == "medium" for f in flags)
        
        if has_severe:
            rule_score = 0.95
            rule_confidence = "high"
        elif has_medium:
            rule_score = 0.6
            rule_confidence = "medium"
        elif flags:
            rule_score = 0.3
            rule_confidence = "low"
        else:
            rule_score = 0.0
            rule_confidence = "low"

        duration_ms = int((time.time() - t0) * 1000)

        return {
            "stage": "rule_moderation",
            "flags": flags,
            "decision": "flagged" if flags else "clean",
            "rule_score": rule_score,
            "rule_confidence": rule_confidence,
            "severe": has_severe,
            "duration_ms": duration_ms
        }

# Global instance for use across modules
engine = DatabaseRuleEngine()

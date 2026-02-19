"""
Video frame extractor using OpenCV.
Samples N evenly-spaced frames from a video file.
"""

import os
import time
from typing import List

import cv2

from config import MAX_VIDEO_FRAMES, UPLOAD_DIR


def extract_frames(video_path: str, max_frames: int = MAX_VIDEO_FRAMES) -> List[str]:
    """
    Extract up to max_frames evenly-spaced frames from a video.
    Saves frames as JPEG images in uploads/frames/<video_stem>/.
    Returns list of frame image paths.
    """
    if not os.path.exists(video_path):
        print(f"[FrameExtractor] Video not found: {video_path}")
        return []

    video_stem = os.path.splitext(os.path.basename(video_path))[0]
    frames_dir = os.path.join(UPLOAD_DIR, "frames", video_stem)
    os.makedirs(frames_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[FrameExtractor] Cannot open video: {video_path}")
        return []

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames <= 0 or fps <= 0:
        cap.release()
        return []

    from config import VIDEO_FRAME_RATE
    # Calculate indices based on FPS
    # If VIDEO_FRAME_RATE = 1, we take a frame every 'fps' frames
    frame_step = max(1, int(fps / VIDEO_FRAME_RATE))
    frame_indices = list(range(0, total_frames, frame_step))
    
    # Cap by MAX_VIDEO_FRAMES
    if len(frame_indices) > max_frames:
        # Take evenly spaced samples from the indices we found
        idx_step = len(frame_indices) // max_frames
        frame_indices = [frame_indices[i * idx_step] for i in range(max_frames)]

    saved_paths = []
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            continue
        frame_path = os.path.join(frames_dir, f"frame_{idx:06d}.jpg")
        cv2.imwrite(frame_path, frame)
        saved_paths.append(frame_path)

    cap.release()
    print(f"[FrameExtractor] Extracted {len(saved_paths)} frames from {video_path}")
    return saved_paths

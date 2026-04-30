import cv2
import numpy as np
from app.utils.image_io import load_video_frames


def analyze_video(path: str, max_frames: int = 30) -> dict:
    frames = load_video_frames(path, max_frames)
    if len(frames) < 2:
        raise ValueError('Video must contain at least 2 frames for motion analysis')
    motion_scores = []
    for previous, current in zip(frames, frames[1:]):
        flow = cv2.calcOpticalFlowFarneback(
            previous,
            current,
            None,
            0.5,
            3,
            15,
            3,
            5,
            1.2,
            0,
        )
        magnitude, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        motion_scores.append(float(np.mean(magnitude)))
    return {
        'status': 'video_analyzed',
        'frame_count': len(frames),
        'average_motion': float(np.mean(motion_scores)),
        'motion_series': motion_scores,
    }

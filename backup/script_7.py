# Create src/utils/video_utils.py
video_utils_content = '''
"""
Video processing utilities for the animated avatar project.
"""

import cv2
import numpy as np
from typing import List, Optional, Tuple, Generator
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_video(video_path: str) -> Tuple[List[np.ndarray], float]:
    """Load video frames and get fps."""
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frames = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame_rgb)
        
        cap.release()
        logger.info(f"Loaded {len(frames)} frames from {video_path} at {fps} fps")
        return frames, fps
        
    except Exception as e:
        logger.error(f"Error loading video {video_path}: {str(e)}")
        raise


def save_video(frames: List[np.ndarray], output_path: str, fps: float = 25.0, 
               codec: str = 'mp4v') -> None:
    """Save frames as video file."""
    try:
        if not frames:
            raise ValueError("No frames to save")
        
        height, width = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*codec)
        
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        for frame in frames:
            if frame.shape[2] == 3:  # RGB
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            else:
                frame_bgr = frame
            writer.write(frame_bgr)
        
        writer.release()
        logger.info(f"Video saved to {output_path} with {len(frames)} frames at {fps} fps")
        
    except Exception as e:
        logger.error(f"Error saving video to {output_path}: {str(e)}")
        raise


def resize_video_frames(frames: List[np.ndarray], 
                       target_size: Tuple[int, int]) -> List[np.ndarray]:
    """Resize all frames to target size."""
    resized_frames = []
    
    for frame in frames:
        resized_frame = cv2.resize(frame, target_size, interpolation=cv2.INTER_LANCZOS4)
        resized_frames.append(resized_frame)
    
    return resized_frames


def extract_frames_at_intervals(video_path: str, interval_seconds: float = 1.0) -> List[np.ndarray]:
    """Extract frames from video at specified intervals."""
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = int(fps * interval_seconds)
        
        frames = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_interval == 0:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(frame_rgb)
            
            frame_count += 1
        
        cap.release()
        logger.info(f"Extracted {len(frames)} frames at {interval_seconds}s intervals")
        return frames
        
    except Exception as e:
        logger.error(f"Error extracting frames from {video_path}: {str(e)}")
        raise


def create_gif_from_frames(frames: List[np.ndarray], output_path: str, 
                          duration: float = 0.1) -> None:
    """Create GIF from frames using PIL."""
    try:
        from PIL import Image
        
        pil_frames = []
        for frame in frames:
            pil_frame = Image.fromarray(frame.astype(np.uint8))
            pil_frames.append(pil_frame)
        
        # Save as GIF
        pil_frames[0].save(
            output_path,
            save_all=True,
            append_images=pil_frames[1:],
            duration=int(duration * 1000),  # Convert to milliseconds
            loop=0
        )
        
        logger.info(f"GIF saved to {output_path}")
        
    except Exception as e:
        logger.error(f"Error creating GIF: {str(e)}")
        raise


def blend_frames(frame1: np.ndarray, frame2: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    """Blend two frames with given alpha."""
    return cv2.addWeighted(frame1, alpha, frame2, 1 - alpha, 0)


def apply_fade_transition(frames: List[np.ndarray], fade_duration: int = 10) -> List[np.ndarray]:
    """Apply fade in/out transition to frame sequence."""
    if len(frames) <= fade_duration * 2:
        return frames
    
    result_frames = []
    
    # Fade in
    for i in range(fade_duration):
        alpha = i / fade_duration
        faded_frame = (frames[i] * alpha).astype(np.uint8)
        result_frames.append(faded_frame)
    
    # Middle frames (no fade)
    result_frames.extend(frames[fade_duration:-fade_duration])
    
    # Fade out
    for i in range(fade_duration):
        alpha = (fade_duration - i) / fade_duration
        idx = len(frames) - fade_duration + i
        faded_frame = (frames[idx] * alpha).astype(np.uint8)
        result_frames.append(faded_frame)
    
    return result_frames


def add_text_to_frame(frame: np.ndarray, text: str, position: Tuple[int, int] = (50, 50),
                     font_scale: float = 1.0, color: Tuple[int, int, int] = (255, 255, 255),
                     thickness: int = 2) -> np.ndarray:
    """Add text overlay to frame."""
    frame_copy = frame.copy()
    
    # Convert RGB to BGR for OpenCV
    if frame.shape[2] == 3:
        frame_copy = cv2.cvtColor(frame_copy, cv2.COLOR_RGB2BGR)
    
    cv2.putText(frame_copy, text, position, cv2.FONT_HERSHEY_SIMPLEX, 
               font_scale, color[::-1], thickness)  # BGR color
    
    # Convert back to RGB
    if frame.shape[2] == 3:
        frame_copy = cv2.cvtColor(frame_copy, cv2.COLOR_BGR2RGB)
    
    return frame_copy


def video_frame_generator(video_path: str) -> Generator[np.ndarray, None, None]:
    """Generator that yields video frames one by one (memory efficient)."""
    cap = cv2.VideoCapture(video_path)
    
    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            yield frame_rgb
    
    finally:
        cap.release()


def get_video_info(video_path: str) -> dict:
    """Get comprehensive video information."""
    try:
        cap = cv2.VideoCapture(video_path)
        
        info = {
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'duration': 0,
            'codec': 'unknown'
        }
        
        if info['fps'] > 0:
            info['duration'] = info['frame_count'] / info['fps']
        
        cap.release()
        return info
        
    except Exception as e:
        logger.error(f"Error getting video info for {video_path}: {str(e)}")
        raise


def stabilize_video_frames(frames: List[np.ndarray]) -> List[np.ndarray]:
    """Basic video stabilization using feature matching."""
    if len(frames) < 2:
        return frames
    
    stabilized_frames = [frames[0]]  # First frame as reference
    
    # Use SIFT or ORB for feature detection
    detector = cv2.ORB_create()
    
    for i in range(1, len(frames)):
        prev_frame_gray = cv2.cvtColor(frames[i-1], cv2.COLOR_RGB2GRAY)
        curr_frame_gray = cv2.cvtColor(frames[i], cv2.COLOR_RGB2GRAY)
        
        # Detect keypoints and descriptors
        kp1, des1 = detector.detectAndCompute(prev_frame_gray, None)
        kp2, des2 = detector.detectAndCompute(curr_frame_gray, None)
        
        if des1 is not None and des2 is not None and len(des1) > 10 and len(des2) > 10:
            # Match features
            matcher = cv2.BFMatcher()
            matches = matcher.knnMatch(des1, des2, k=2)
            
            # Apply ratio test
            good_matches = []
            for match_pair in matches:
                if len(match_pair) == 2:
                    m, n = match_pair
                    if m.distance < 0.75 * n.distance:
                        good_matches.append(m)
            
            if len(good_matches) > 10:
                # Extract matched points
                src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
                dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)
                
                # Find transformation matrix
                transform_matrix, mask = cv2.estimateAffinePartial2D(dst_pts, src_pts)
                
                if transform_matrix is not None:
                    # Apply transformation to stabilize
                    h, w = frames[i].shape[:2]
                    stabilized_frame = cv2.warpAffine(frames[i], transform_matrix, (w, h))
                    stabilized_frames.append(stabilized_frame)
                else:
                    stabilized_frames.append(frames[i])
            else:
                stabilized_frames.append(frames[i])
        else:
            stabilized_frames.append(frames[i])
    
    return stabilized_frames
'''

with open("animated-avatar-project/src/utils/video_utils.py", "w") as f:
    f.write(video_utils_content.strip())

print("Created src/utils/video_utils.py")
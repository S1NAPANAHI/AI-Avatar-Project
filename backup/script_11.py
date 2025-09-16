# Create src/animation/__init__.py
animation_init_content = '''
"""
Animation module for creating animated avatars with lip-sync and expressions.
"""

from .lip_sync import Wav2LipAnimator, LipSyncProcessor
from .expression_animator import ExpressionAnimator, FacialExpressionController
from .avatar_animator import AvatarAnimator

__all__ = [
    'Wav2LipAnimator', 'LipSyncProcessor', 
    'ExpressionAnimator', 'FacialExpressionController',
    'AvatarAnimator'
]
'''

with open("animated-avatar-project/src/animation/__init__.py", "w") as f:
    f.write(animation_init_content.strip())

# Create src/animation/lip_sync.py
lip_sync_content = '''
"""
Lip-sync animation using Wav2Lip and custom implementations.
"""

import cv2
import numpy as np
import torch
import librosa
from typing import List, Optional, Tuple, Dict, Any
import logging
from pathlib import Path
import subprocess

from ..utils.helpers import TaskResult, generate_unique_id
from ..utils.image_utils import resize_image
from ..utils.video_utils import save_video, load_video
from ..config import settings

logger = logging.getLogger(__name__)


class Wav2LipAnimator:
    """Lip-sync animation using Wav2Lip model."""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or settings.wav2lip_model_path
        self.device = torch.device("cuda" if settings.use_gpu and torch.cuda.is_available() else "cpu")
        self.model = None
        
        # Wav2Lip specific parameters
        self.img_size = 96
        self.fps = 25
    
    def load_model(self) -> TaskResult:
        """Load Wav2Lip model."""
        try:
            if not Path(self.model_path).exists():
                return TaskResult(
                    success=False,
                    error=f"Wav2Lip model not found at {self.model_path}. Please download it first."
                )
            
            # This is a placeholder for actual Wav2Lip model loading
            # In practice, you would load the actual model here
            logger.info(f"Loading Wav2Lip model from {self.model_path}")
            
            # Placeholder model loading
            self.model = "wav2lip_model_placeholder"
            
            logger.info("Wav2Lip model loaded successfully")
            return TaskResult(success=True, data="Model loaded")
            
        except Exception as e:
            logger.error(f"Error loading Wav2Lip model: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def generate_lip_sync_video(self, face_image: np.ndarray, 
                               audio_file: str,
                               output_path: str = None) -> TaskResult:
        """
        Generate lip-synced video from face image and audio.
        
        Args:
            face_image: Face image for animation
            audio_file: Path to audio file
            output_path: Output video path
        """
        try:
            if self.model is None:
                load_result = self.load_model()
                if not load_result.success:
                    return load_result
            
            # Load and preprocess audio
            audio_result = self._preprocess_audio(audio_file)
            if not audio_result.success:
                return audio_result
            
            audio_data = audio_result.data
            
            # Generate frames with lip sync
            frames_result = self._generate_lip_sync_frames(face_image, audio_data)
            if not frames_result.success:
                return frames_result
            
            frames = frames_result.data
            
            # Save video if output path provided
            if output_path:
                save_video(frames, output_path, fps=self.fps)
            
            metadata = {
                'animation_type': 'lip_sync',
                'audio_file': audio_file,
                'frame_count': len(frames),
                'fps': self.fps,
                'duration': len(frames) / self.fps,
                'avatar_id': generate_unique_id()
            }
            
            return TaskResult(
                success=True,
                data=frames,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error generating lip-sync video: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _preprocess_audio(self, audio_file: str) -> TaskResult:
        """Preprocess audio for Wav2Lip."""
        try:
            # Load audio
            audio, sr = librosa.load(audio_file, sr=settings.audio_sample_rate)
            
            # Extract audio features (mel spectrogram)
            mel_spectrogram = librosa.feature.melspectrogram(
                y=audio,
                sr=sr,
                n_mels=80,
                fmax=8000
            )
            
            # Convert to log scale
            mel_spectrogram = librosa.power_to_db(mel_spectrogram, ref=np.max)
            
            # Normalize
            mel_spectrogram = (mel_spectrogram - mel_spectrogram.mean()) / mel_spectrogram.std()
            
            return TaskResult(
                success=True,
                data={
                    'mel_spectrogram': mel_spectrogram,
                    'audio_raw': audio,
                    'sample_rate': sr,
                    'duration': len(audio) / sr
                }
            )
            
        except Exception as e:
            logger.error(f"Error preprocessing audio {audio_file}: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _generate_lip_sync_frames(self, face_image: np.ndarray, 
                                 audio_data: Dict[str, Any]) -> TaskResult:
        """Generate lip-synced frames (placeholder implementation)."""
        try:
            mel_spectrogram = audio_data['mel_spectrogram']
            duration = audio_data['duration']
            
            # Calculate number of frames needed
            num_frames = int(duration * self.fps)
            
            # Resize face image to match Wav2Lip input size
            face_resized = resize_image(face_image, (self.img_size, self.img_size))
            
            # This is a placeholder implementation
            # In practice, you would use the actual Wav2Lip model here
            frames = []
            
            for frame_idx in range(num_frames):
                # Placeholder: just duplicate the face with slight variations
                # Real implementation would use Wav2Lip to generate mouth movements
                frame = face_resized.copy()
                
                # Add slight random variation to simulate lip movement
                noise = np.random.normal(0, 2, frame.shape).astype(np.int8)
                frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)
                
                frames.append(frame)
            
            # Resize frames back to target size
            final_frames = []
            for frame in frames:
                resized_frame = resize_image(frame, settings.avatar_output_size)
                final_frames.append(resized_frame)
            
            return TaskResult(
                success=True,
                data=final_frames
            )
            
        except Exception as e:
            logger.error(f"Error generating lip-sync frames: {str(e)}")
            return TaskResult(success=False, error=str(e))


class LipSyncProcessor:
    """Higher-level lip-sync processing with multiple backend options."""
    
    def __init__(self):
        self.wav2lip_animator = Wav2LipAnimator()
        self.available_backends = ['wav2lip', 'custom']
    
    def process_lip_sync(self, avatar_image: np.ndarray,
                        audio_file: str,
                        backend: str = 'wav2lip',
                        **kwargs) -> TaskResult:
        """Process lip-sync animation with specified backend."""
        
        if backend == 'wav2lip':
            return self.wav2lip_animator.generate_lip_sync_video(
                face_image=avatar_image,
                audio_file=audio_file,
                **kwargs
            )
        elif backend == 'custom':
            return self._custom_lip_sync(avatar_image, audio_file, **kwargs)
        else:
            return TaskResult(
                success=False,
                error=f"Unknown backend: {backend}. Available: {self.available_backends}"
            )
    
    def _custom_lip_sync(self, avatar_image: np.ndarray,
                        audio_file: str, **kwargs) -> TaskResult:
        """Custom lip-sync implementation using audio energy."""
        try:
            # Load audio
            audio, sr = librosa.load(audio_file, sr=settings.audio_sample_rate)
            duration = len(audio) / sr
            
            # Calculate audio energy over time
            hop_length = 512
            frame_length = 2048
            
            # RMS energy
            rms = librosa.feature.rms(
                y=audio, 
                frame_length=frame_length, 
                hop_length=hop_length
            )[0]
            
            # Convert to video frame timestamps
            time_frames = librosa.frames_to_time(
                np.arange(len(rms)), 
                sr=sr, 
                hop_length=hop_length
            )
            
            # Generate video frames
            fps = settings.video_fps
            num_video_frames = int(duration * fps)
            video_timestamps = np.linspace(0, duration, num_video_frames)
            
            # Interpolate audio energy to video frame rate
            energy_interpolated = np.interp(video_timestamps, time_frames, rms)
            
            # Normalize energy
            energy_normalized = (energy_interpolated - energy_interpolated.min()) / \\
                              (energy_interpolated.max() - energy_interpolated.min())
            
            # Generate frames with mouth movement based on audio energy
            frames = []
            base_avatar = resize_image(avatar_image, settings.avatar_output_size)
            
            for i, energy in enumerate(energy_normalized):
                frame = base_avatar.copy()
                
                # Simple mouth animation based on energy
                # This is a very basic implementation
                mouth_opening = int(energy * 10)  # Scale energy to mouth opening
                
                # Apply simple mouth deformation (placeholder)
                if mouth_opening > 3:
                    # Add slight brightness variation in mouth region (very basic)
                    height, width = frame.shape[:2]
                    mouth_region = frame[int(height*0.6):int(height*0.8), 
                                       int(width*0.3):int(width*0.7)]
                    mouth_region = np.clip(mouth_region + mouth_opening, 0, 255)
                    frame[int(height*0.6):int(height*0.8), 
                          int(width*0.3):int(width*0.7)] = mouth_region
                
                frames.append(frame)
            
            metadata = {
                'animation_type': 'custom_lip_sync',
                'backend': 'custom',
                'audio_file': audio_file,
                'frame_count': len(frames),
                'fps': fps,
                'duration': duration
            }
            
            return TaskResult(
                success=True,
                data=frames,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error in custom lip-sync: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def create_silent_video(self, avatar_image: np.ndarray,
                           duration: float,
                           expression: str = 'neutral') -> TaskResult:
        """Create a silent video with subtle expressions."""
        try:
            fps = settings.video_fps
            num_frames = int(duration * fps)
            
            base_avatar = resize_image(avatar_image, settings.avatar_output_size)
            frames = []
            
            for i in range(num_frames):
                frame = base_avatar.copy()
                
                # Add subtle expression variations
                if expression == 'blink':
                    # Simple blink animation every 3 seconds
                    blink_cycle = int(3 * fps)
                    if i % blink_cycle < 3:  # Blink for 3 frames
                        # Darken eye region (very basic)
                        height, width = frame.shape[:2]
                        eye_region = frame[int(height*0.35):int(height*0.45), :]
                        eye_region = np.clip(eye_region * 0.7, 0, 255).astype(np.uint8)
                        frame[int(height*0.35):int(height*0.45), :] = eye_region
                
                frames.append(frame)
            
            metadata = {
                'animation_type': 'silent_video',
                'expression': expression,
                'frame_count': len(frames),
                'fps': fps,
                'duration': duration
            }
            
            return TaskResult(
                success=True,
                data=frames,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error creating silent video: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def add_audio_to_video(self, video_frames: List[np.ndarray],
                          audio_file: str,
                          output_path: str,
                          fps: float = None) -> TaskResult:
        """Combine video frames with audio using ffmpeg."""
        try:
            fps = fps or settings.video_fps
            
            # Save video without audio first
            temp_video = output_path.replace('.mp4', '_temp.mp4')
            save_video(video_frames, temp_video, fps=fps)
            
            # Use ffmpeg to combine video and audio
            ffmpeg_cmd = [
                'ffmpeg', '-y',
                '-i', temp_video,
                '-i', audio_file,
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-strict', 'experimental',
                output_path
            ]
            
            result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"FFmpeg error: {result.stderr}")
                return TaskResult(
                    success=False,
                    error=f"Failed to combine audio and video: {result.stderr}"
                )
            
            # Clean up temporary file
            Path(temp_video).unlink(missing_ok=True)
            
            return TaskResult(
                success=True,
                data=output_path,
                metadata={
                    'final_video_path': output_path,
                    'has_audio': True,
                    'fps': fps
                }
            )
            
        except Exception as e:
            logger.error(f"Error adding audio to video: {str(e)}")
            return TaskResult(success=False, error=str(e))
'''

with open("animated-avatar-project/src/animation/lip_sync.py", "w") as f:
    f.write(lip_sync_content.strip())

print("Created src/animation/__init__.py and src/animation/lip_sync.py")
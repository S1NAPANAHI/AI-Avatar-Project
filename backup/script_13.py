# Create src/animation/avatar_animator.py
avatar_animator_content = '''
"""
Main avatar animator combining lip-sync and expression animation.
"""

import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
from pathlib import Path

from .lip_sync import LipSyncProcessor, Wav2LipAnimator
from .expression_animator import FacialExpressionController, Expression
from ..utils.helpers import TaskResult, generate_unique_id
from ..utils.video_utils import save_video, create_gif_from_frames
from ..config import settings

logger = logging.getLogger(__name__)


class AvatarAnimator:
    """Main class for creating complete animated avatars."""
    
    def __init__(self):
        self.lip_sync_processor = LipSyncProcessor()
        self.expression_controller = FacialExpressionController()
    
    def create_talking_avatar(self, avatar_image: np.ndarray,
                             audio_file: str,
                             expression_style: str = 'natural',
                             output_path: str = None,
                             include_expressions: bool = True) -> TaskResult:
        """
        Create a complete talking avatar with lip-sync and expressions.
        
        Args:
            avatar_image: Base avatar image
            audio_file: Path to audio file
            expression_style: Style of expressions ('natural', 'enthusiastic', 'calm')
            output_path: Output video path
            include_expressions: Whether to include facial expressions
        """
        try:
            # Get audio duration
            import librosa
            audio, sr = librosa.load(audio_file, sr=settings.audio_sample_rate)
            duration = len(audio) / sr
            
            logger.info(f"Creating talking avatar for {duration:.2f} seconds of audio")
            
            # Step 1: Generate lip-sync animation
            lip_sync_result = self.lip_sync_processor.process_lip_sync(
                avatar_image=avatar_image,
                audio_file=audio_file,
                backend='wav2lip'  # or 'custom'
            )
            
            if not lip_sync_result.success:
                return lip_sync_result
            
            base_frames = lip_sync_result.data
            
            # Step 2: Add expressions if requested
            if include_expressions:
                expression_result = self._add_expressions_to_frames(
                    frames=base_frames,
                    avatar_image=avatar_image,
                    duration=duration,
                    style=expression_style
                )
                
                if expression_result.success:
                    final_frames = expression_result.data
                else:
                    logger.warning(f"Expression animation failed: {expression_result.error}")
                    final_frames = base_frames
            else:
                final_frames = base_frames
            
            # Step 3: Save final video with audio
            if output_path:
                save_result = self.lip_sync_processor.add_audio_to_video(
                    video_frames=final_frames,
                    audio_file=audio_file,
                    output_path=output_path
                )
                
                if not save_result.success:
                    logger.warning(f"Failed to add audio: {save_result.error}")
                    # Save video without audio as fallback
                    video_path = output_path.replace('.mp4', '_no_audio.mp4')
                    save_video(final_frames, video_path, fps=settings.video_fps)
                    output_path = video_path
            
            metadata = {
                'animation_type': 'talking_avatar',
                'audio_file': audio_file,
                'duration': duration,
                'frame_count': len(final_frames),
                'fps': settings.video_fps,
                'includes_expressions': include_expressions,
                'expression_style': expression_style,
                'output_path': output_path,
                'avatar_id': generate_unique_id()
            }
            
            return TaskResult(
                success=True,
                data=final_frames,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error creating talking avatar: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _add_expressions_to_frames(self, frames: List[np.ndarray],
                                  avatar_image: np.ndarray,
                                  duration: float,
                                  style: str) -> TaskResult:
        """Add facial expressions to existing lip-sync frames."""
        try:
            # Generate expression timeline based on style
            expression_frames = self._generate_expression_timeline(
                avatar_image, duration, style
            )
            
            if not expression_frames.success:
                return expression_frames
            
            expr_frames = expression_frames.data
            
            # Blend expression frames with lip-sync frames
            if len(expr_frames) != len(frames):
                logger.warning("Expression and lip-sync frame counts don't match, adjusting...")
                # Adjust frame counts
                min_frames = min(len(frames), len(expr_frames))
                frames = frames[:min_frames]
                expr_frames = expr_frames[:min_frames]
            
            # Blend frames
            blended_frames = []
            for lip_frame, expr_frame in zip(frames, expr_frames):
                # Simple blending - in practice you might use more sophisticated methods
                blended = self._blend_lip_sync_with_expression(lip_frame, expr_frame)
                blended_frames.append(blended)
            
            return TaskResult(
                success=True,
                data=blended_frames
            )
            
        except Exception as e:
            logger.error(f"Error adding expressions to frames: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _generate_expression_timeline(self, avatar_image: np.ndarray,
                                    duration: float,
                                    style: str) -> TaskResult:
        """Generate expression animation timeline based on style."""
        try:
            base_expression = Expression.NEUTRAL
            
            if style == 'natural':
                # Natural talking expressions
                return self.expression_controller.create_talking_expressions(
                    avatar_image, duration, base_expression
                )
            
            elif style == 'enthusiastic':
                # More animated with happy expressions
                sequence = [
                    (Expression.HAPPY, duration * 0.3),
                    (Expression.EXCITED, duration * 0.2),
                    (Expression.HAPPY, duration * 0.3),
                    (Expression.NEUTRAL, duration * 0.2)
                ]
                return self.expression_controller.create_expression_sequence(
                    avatar_image, sequence
                )
            
            elif style == 'calm':
                # Subtle, calm expressions
                sequence = [
                    (Expression.NEUTRAL, duration * 0.4),
                    (Expression.THINKING, duration * 0.3),
                    (Expression.NEUTRAL, duration * 0.3)
                ]
                return self.expression_controller.create_expression_sequence(
                    avatar_image, sequence
                )
            
            else:
                # Default to natural
                return self.expression_controller.create_talking_expressions(
                    avatar_image, duration, base_expression
                )
                
        except Exception as e:
            logger.error(f"Error generating expression timeline: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _blend_lip_sync_with_expression(self, lip_frame: np.ndarray,
                                       expr_frame: np.ndarray) -> np.ndarray:
        """Blend lip-sync frame with expression frame."""
        # Simple weighted blend
        # In practice, you might use face landmarks to blend different regions differently
        
        # Focus more on lip-sync for mouth region, expressions for eyes/forehead
        height, width = lip_frame.shape[:2]
        
        result = lip_frame.copy().astype(np.float32)
        expr_float = expr_frame.astype(np.float32)
        
        # Upper face (eyes, forehead) - more from expression
        upper_region = slice(0, int(height * 0.6))
        result[upper_region] = 0.3 * result[upper_region] + 0.7 * expr_float[upper_region]
        
        # Lower face (mouth, chin) - more from lip-sync
        lower_region = slice(int(height * 0.6), height)
        result[lower_region] = 0.8 * result[lower_region] + 0.2 * expr_float[lower_region]
        
        return np.clip(result, 0, 255).astype(np.uint8)
    
    def create_animated_avatar_gif(self, avatar_image: np.ndarray,
                                  animation_type: str = 'idle',
                                  duration: float = 3.0,
                                  output_path: str = None) -> TaskResult:
        """Create animated GIF avatar for profile pictures, etc."""
        try:
            fps = 15  # Lower FPS for GIFs
            
            if animation_type == 'idle':
                # Subtle idle animation
                frames = self._create_idle_animation(avatar_image, duration, fps)
            elif animation_type == 'blink':
                # Blinking animation
                frames = self._create_blink_animation(avatar_image, duration, fps)
            elif animation_type == 'nod':
                # Nodding animation
                frames = self._create_nod_animation(avatar_image, duration, fps)
            else:
                return TaskResult(
                    success=False,
                    error=f"Unknown animation type: {animation_type}"
                )
            
            if output_path:
                create_gif_from_frames(frames, output_path, duration=1.0/fps)
            
            metadata = {
                'animation_type': f'gif_{animation_type}',
                'duration': duration,
                'fps': fps,
                'frame_count': len(frames),
                'output_path': output_path
            }
            
            return TaskResult(
                success=True,
                data=frames,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error creating animated GIF: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _create_idle_animation(self, avatar_image: np.ndarray,
                              duration: float, fps: float) -> List[np.ndarray]:
        """Create subtle idle animation."""
        num_frames = int(duration * fps)
        frames = []
        
        for i in range(num_frames):
            # Very subtle breathing-like effect
            t = i / num_frames
            scale_factor = 1.0 + 0.005 * np.sin(t * 4 * np.pi)  # Subtle scale change
            
            # Apply very slight brightness variation
            brightness_factor = 1.0 + 0.02 * np.sin(t * 2 * np.pi)
            
            frame = avatar_image.copy().astype(np.float32)
            frame = np.clip(frame * brightness_factor, 0, 255).astype(np.uint8)
            
            frames.append(frame)
        
        return frames
    
    def _create_blink_animation(self, avatar_image: np.ndarray,
                               duration: float, fps: float) -> List[np.ndarray]:
        """Create blinking animation."""
        num_frames = int(duration * fps)
        blink_interval = int(fps * 2)  # Blink every 2 seconds
        blink_duration = 3  # 3 frames for blink
        
        frames = []
        
        for i in range(num_frames):
            frame = avatar_image.copy()
            
            # Check if we should blink
            if (i % blink_interval) < blink_duration:
                # Simple blink by darkening eye region
                height, width = frame.shape[:2]
                eye_region = slice(int(height * 0.35), int(height * 0.5))
                frame[eye_region] = np.clip(frame[eye_region] * 0.3, 0, 255).astype(np.uint8)
            
            frames.append(frame)
        
        return frames
    
    def _create_nod_animation(self, avatar_image: np.ndarray,
                             duration: float, fps: float) -> List[np.ndarray]:
        """Create nodding animation."""
        num_frames = int(duration * fps)
        frames = []
        
        for i in range(num_frames):
            # Simple nodding by shifting image slightly up/down
            t = i / num_frames
            vertical_offset = int(3 * np.sin(t * 4 * np.pi))  # Small vertical movement
            
            frame = avatar_image.copy()
            
            if vertical_offset != 0:
                # Shift image vertically
                if vertical_offset > 0:
                    frame[:-vertical_offset] = frame[vertical_offset:]
                    frame[-vertical_offset:] = frame[-vertical_offset-1:-vertical_offset]
                else:
                    frame[-vertical_offset:] = frame[:vertical_offset]
                    frame[:-vertical_offset] = frame[1-vertical_offset:1]
            
            frames.append(frame)
        
        return frames
    
    def batch_animate_avatars(self, avatar_images: List[np.ndarray],
                             audio_files: List[str],
                             output_dir: str,
                             **kwargs) -> List[TaskResult]:
        """Batch process multiple avatars."""
        results = []
        
        if len(avatar_images) != len(audio_files):
            logger.error("Number of avatars and audio files must match")
            return [TaskResult(success=False, error="Mismatched inputs")]
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        for i, (avatar, audio_file) in enumerate(zip(avatar_images, audio_files)):
            logger.info(f"Processing avatar {i+1}/{len(avatar_images)}")
            
            output_file = output_path / f"animated_avatar_{i:03d}.mp4"
            
            result = self.create_talking_avatar(
                avatar_image=avatar,
                audio_file=audio_file,
                output_path=str(output_file),
                **kwargs
            )
            
            result.metadata['batch_index'] = i
            results.append(result)
        
        return results
    
    def get_animation_options(self) -> Dict[str, List[str]]:
        """Get available animation options."""
        return {
            'expression_styles': ['natural', 'enthusiastic', 'calm'],
            'gif_animations': ['idle', 'blink', 'nod'],
            'lip_sync_backends': self.lip_sync_processor.available_backends,
            'expressions': self.expression_controller.get_available_expressions()
        }
'''

with open("animated-avatar-project/src/animation/avatar_animator.py", "w") as f:
    f.write(avatar_animator_content.strip())

print("Created src/animation/avatar_animator.py")
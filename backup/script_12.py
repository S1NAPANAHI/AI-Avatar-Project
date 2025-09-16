# Create src/animation/expression_animator.py
expression_animator_content = '''
"""
Facial expression animation for avatars.
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Any, Optional
import logging
from enum import Enum

from ..utils.helpers import TaskResult, generate_unique_id
from ..utils.image_utils import resize_image, blend_frames
from ..config import settings

logger = logging.getLogger(__name__)


class Expression(Enum):
    """Facial expression types."""
    NEUTRAL = "neutral"
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    SURPRISED = "surprised"
    DISGUSTED = "disgusted"
    FEARFUL = "fearful"
    EXCITED = "excited"
    CONFUSED = "confused"
    THINKING = "thinking"


class ExpressionAnimator:
    """Animate facial expressions on avatar images."""
    
    def __init__(self):
        self.expression_templates = self._load_expression_templates()
        self.transition_frames = 10  # Frames for smooth transitions
    
    def _load_expression_templates(self) -> Dict[Expression, Dict]:
        """Load expression transformation templates."""
        # These are simplified transformation parameters
        # In a real implementation, you would have trained models or more sophisticated methods
        
        templates = {
            Expression.HAPPY: {
                'mouth_curve': 0.3,
                'eye_squint': 0.2,
                'cheek_lift': 0.25,
                'brightness_adjustment': 1.05
            },
            Expression.SAD: {
                'mouth_curve': -0.4,
                'eyebrow_down': 0.3,
                'eye_droop': 0.2,
                'brightness_adjustment': 0.95
            },
            Expression.ANGRY: {
                'eyebrow_furrow': 0.4,
                'mouth_tighten': 0.3,
                'eye_narrow': 0.3,
                'contrast_adjustment': 1.1
            },
            Expression.SURPRISED: {
                'eye_widen': 0.4,
                'eyebrow_raise': 0.3,
                'mouth_open': 0.3,
                'brightness_adjustment': 1.1
            },
            Expression.NEUTRAL: {
                # Baseline - no modifications
            }
        }
        
        return templates
    
    def animate_expression(self, avatar_image: np.ndarray,
                          target_expression: Expression,
                          duration: float = 2.0,
                          fps: float = None) -> TaskResult:
        """
        Animate avatar from neutral to target expression.
        
        Args:
            avatar_image: Base avatar image
            target_expression: Target facial expression
            duration: Animation duration in seconds
            fps: Frames per second
        """
        try:
            fps = fps or settings.video_fps
            num_frames = int(duration * fps)
            
            if target_expression not in self.expression_templates:
                return TaskResult(
                    success=False,
                    error=f"Unknown expression: {target_expression}"
                )
            
            # Generate transition frames
            frames = self._generate_expression_transition(
                avatar_image,
                Expression.NEUTRAL,
                target_expression,
                num_frames
            )
            
            metadata = {
                'animation_type': 'expression',
                'target_expression': target_expression.value,
                'duration': duration,
                'fps': fps,
                'frame_count': len(frames)
            }
            
            return TaskResult(
                success=True,
                data=frames,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error animating expression: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _generate_expression_transition(self, base_image: np.ndarray,
                                      start_expression: Expression,
                                      end_expression: Expression,
                                      num_frames: int) -> List[np.ndarray]:
        """Generate smooth transition between expressions."""
        frames = []
        
        start_params = self.expression_templates.get(start_expression, {})
        end_params = self.expression_templates.get(end_expression, {})
        
        for frame_idx in range(num_frames):
            # Calculate interpolation factor (0 to 1)
            t = frame_idx / (num_frames - 1)
            
            # Apply smooth easing
            t_smooth = self._ease_in_out(t)
            
            # Interpolate expression parameters
            current_params = self._interpolate_params(start_params, end_params, t_smooth)
            
            # Apply expression to image
            frame = self._apply_expression_transform(base_image, current_params)
            frames.append(frame)
        
        return frames
    
    def _interpolate_params(self, start_params: Dict, end_params: Dict, t: float) -> Dict:
        """Interpolate between expression parameters."""
        interpolated = {}
        
        # Get all unique parameter keys
        all_keys = set(start_params.keys()) | set(end_params.keys())
        
        for key in all_keys:
            start_val = start_params.get(key, 0.0)
            end_val = end_params.get(key, 0.0)
            interpolated[key] = start_val + (end_val - start_val) * t
        
        return interpolated
    
    def _ease_in_out(self, t: float) -> float:
        """Apply smooth easing function."""
        return t * t * (3.0 - 2.0 * t)
    
    def _apply_expression_transform(self, image: np.ndarray, params: Dict) -> np.ndarray:
        """Apply expression transformation to image (simplified implementation)."""
        transformed = image.copy()
        height, width = image.shape[:2]
        
        # This is a very simplified implementation
        # In practice, you would use facial landmarks and more sophisticated transformations
        
        # Brightness adjustment
        if 'brightness_adjustment' in params:
            factor = params['brightness_adjustment']
            transformed = np.clip(transformed * factor, 0, 255).astype(np.uint8)
        
        # Contrast adjustment
        if 'contrast_adjustment' in params:
            factor = params['contrast_adjustment']
            mean = transformed.mean()
            transformed = np.clip((transformed - mean) * factor + mean, 0, 255).astype(np.uint8)
        
        # Simple regional modifications based on expression
        if 'mouth_curve' in params:
            # Modify mouth region
            mouth_y1, mouth_y2 = int(height * 0.6), int(height * 0.8)
            mouth_x1, mouth_x2 = int(width * 0.3), int(width * 0.7)
            
            curve_strength = params['mouth_curve']
            if abs(curve_strength) > 0.1:
                mouth_region = transformed[mouth_y1:mouth_y2, mouth_x1:mouth_x2]
                # Apply slight brightness change to simulate mouth curve
                brightness_change = int(curve_strength * 20)
                mouth_region = np.clip(mouth_region + brightness_change, 0, 255)
                transformed[mouth_y1:mouth_y2, mouth_x1:mouth_x2] = mouth_region
        
        if 'eye_squint' in params or 'eye_widen' in params:
            # Modify eye region
            eye_y1, eye_y2 = int(height * 0.35), int(height * 0.5)
            
            squint = params.get('eye_squint', 0)
            widen = params.get('eye_widen', 0)
            
            if abs(squint) > 0.1 or abs(widen) > 0.1:
                eye_region = transformed[eye_y1:eye_y2, :]
                brightness_change = int((squint * -15) + (widen * 10))
                eye_region = np.clip(eye_region + brightness_change, 0, 255)
                transformed[eye_y1:eye_y2, :] = eye_region
        
        return transformed


class FacialExpressionController:
    """High-level controller for facial expression sequences."""
    
    def __init__(self):
        self.animator = ExpressionAnimator()
    
    def create_expression_sequence(self, avatar_image: np.ndarray,
                                 expression_sequence: List[Tuple[Expression, float]],
                                 fps: float = None) -> TaskResult:
        """
        Create a sequence of expressions with specified durations.
        
        Args:
            avatar_image: Base avatar image
            expression_sequence: List of (expression, duration) tuples
            fps: Frames per second
        """
        try:
            fps = fps or settings.video_fps
            all_frames = []
            current_expression = Expression.NEUTRAL
            
            for target_expression, duration in expression_sequence:
                # Animate to next expression
                transition_result = self.animator.animate_expression(
                    avatar_image,
                    target_expression,
                    duration,
                    fps
                )
                
                if not transition_result.success:
                    return transition_result
                
                all_frames.extend(transition_result.data)
                current_expression = target_expression
            
            # Return to neutral at the end
            if current_expression != Expression.NEUTRAL:
                neutral_result = self.animator.animate_expression(
                    avatar_image,
                    Expression.NEUTRAL,
                    1.0,  # 1 second return to neutral
                    fps
                )
                
                if neutral_result.success:
                    all_frames.extend(neutral_result.data)
            
            total_duration = sum(duration for _, duration in expression_sequence)
            if current_expression != Expression.NEUTRAL:
                total_duration += 1.0  # Add neutral return time
            
            metadata = {
                'animation_type': 'expression_sequence',
                'expression_sequence': [(exp.value, dur) for exp, dur in expression_sequence],
                'total_duration': total_duration,
                'fps': fps,
                'frame_count': len(all_frames)
            }
            
            return TaskResult(
                success=True,
                data=all_frames,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error creating expression sequence: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def create_talking_expressions(self, avatar_image: np.ndarray,
                                  audio_duration: float,
                                  base_expression: Expression = Expression.NEUTRAL,
                                  fps: float = None) -> TaskResult:
        """Create natural talking expressions for given audio duration."""
        try:
            fps = fps or settings.video_fps
            
            # Create a natural talking sequence
            # Vary between neutral and slight smile with occasional other expressions
            
            talking_sequence = []
            remaining_time = audio_duration
            
            while remaining_time > 0:
                # Mostly neutral with variations
                if np.random.random() < 0.7:
                    expression = base_expression
                    duration = min(np.random.uniform(1.0, 3.0), remaining_time)
                elif np.random.random() < 0.5:
                    expression = Expression.HAPPY
                    duration = min(np.random.uniform(0.5, 2.0), remaining_time)
                else:
                    expression = Expression.THINKING
                    duration = min(np.random.uniform(0.5, 1.5), remaining_time)
                
                talking_sequence.append((expression, duration))
                remaining_time -= duration
            
            return self.create_expression_sequence(avatar_image, talking_sequence, fps)
            
        except Exception as e:
            logger.error(f"Error creating talking expressions: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def get_available_expressions(self) -> List[str]:
        """Get list of available expressions."""
        return [expr.value for expr in Expression]
    
    def preview_expression(self, avatar_image: np.ndarray,
                          expression: Expression,
                          strength: float = 1.0) -> TaskResult:
        """Preview a single expression at given strength."""
        try:
            # Get expression parameters
            params = self.animator.expression_templates.get(expression, {})
            
            # Scale parameters by strength
            scaled_params = {key: value * strength for key, value in params.items()}
            
            # Apply expression
            preview_image = self.animator._apply_expression_transform(avatar_image, scaled_params)
            
            metadata = {
                'expression': expression.value,
                'strength': strength,
                'preview': True
            }
            
            return TaskResult(
                success=True,
                data=preview_image,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error creating expression preview: {str(e)}")
            return TaskResult(success=False, error=str(e))
'''

with open("animated-avatar-project/src/animation/expression_animator.py", "w") as f:
    f.write(expression_animator_content.strip())

print("Created src/animation/expression_animator.py")
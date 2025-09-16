# Create src/preprocessing/image_preprocessor.py
image_preprocessor_content = '''
"""
Image preprocessing pipeline for avatar generation.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from pathlib import Path

from ..utils.image_utils import (
    load_image, save_image, resize_image, enhance_image, 
    normalize_image, denormalize_image, apply_gaussian_blur
)
from ..utils.helpers import TaskResult
from .crop_face import FaceCropper
from ..config import settings

logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """Complete image preprocessing pipeline for avatar generation."""
    
    def __init__(self, target_size: Tuple[int, int] = None):
        self.target_size = target_size or settings.avatar_output_size
        self.face_cropper = FaceCropper(output_size=self.target_size)
    
    def preprocess_for_avatar_generation(self, image: np.ndarray,
                                       preprocessing_config: Dict[str, Any] = None) -> TaskResult:
        """
        Complete preprocessing pipeline for avatar generation.
        
        Args:
            image: Input image in RGB format
            preprocessing_config: Configuration for preprocessing steps
        
        Returns:
            TaskResult with preprocessed image and metadata
        """
        config = preprocessing_config or self._get_default_preprocessing_config()
        
        try:
            metadata = {'preprocessing_steps': []}
            processed_image = image.copy()
            
            # Step 1: Face detection and cropping
            if config.get('crop_face', True):
                crop_result = self.face_cropper.crop_face_from_image(
                    processed_image, 
                    padding=config.get('face_padding', 0.3)
                )
                
                if not crop_result.success:
                    return TaskResult(
                        success=False,
                        error=f"Face cropping failed: {crop_result.error}"
                    )
                
                processed_image = crop_result.data
                metadata['face_bbox'] = crop_result.metadata.get('original_bbox')
                metadata['preprocessing_steps'].append('face_crop')
            
            # Step 2: Resize to target size
            if config.get('resize', True):
                processed_image = resize_image(
                    processed_image, 
                    self.target_size, 
                    maintain_aspect=config.get('maintain_aspect', True)
                )
                metadata['preprocessing_steps'].append('resize')
                metadata['target_size'] = self.target_size
            
            # Step 3: Image enhancement
            if config.get('enhance', True):
                enhancement_params = config.get('enhancement_params', {})
                processed_image = enhance_image(
                    processed_image,
                    brightness=enhancement_params.get('brightness', 1.05),
                    contrast=enhancement_params.get('contrast', 1.1),
                    saturation=enhancement_params.get('saturation', 1.05)
                )
                metadata['preprocessing_steps'].append('enhance')
                metadata['enhancement_params'] = enhancement_params
            
            # Step 4: Noise reduction (optional)
            if config.get('denoise', False):
                kernel_size = config.get('denoise_kernel_size', 3)
                sigma = config.get('denoise_sigma', 0.5)
                processed_image = apply_gaussian_blur(processed_image, kernel_size, sigma)
                metadata['preprocessing_steps'].append('denoise')
            
            # Step 5: Normalization for model input
            if config.get('normalize', True):
                normalized_image = normalize_image(processed_image)
                metadata['preprocessing_steps'].append('normalize')
                
                # Keep both normalized and denormalized versions
                result_data = {
                    'normalized': normalized_image,
                    'denormalized': processed_image,
                    'original_shape': image.shape
                }
            else:
                result_data = {
                    'image': processed_image,
                    'original_shape': image.shape
                }
            
            # Step 6: Quality assessment
            quality_metrics = self._assess_image_quality(processed_image)
            metadata['quality_metrics'] = quality_metrics
            
            return TaskResult(
                success=True,
                data=result_data,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error in preprocessing pipeline: {str(e)}")
            return TaskResult(
                success=False,
                error=str(e)
            )
    
    def preprocess_batch(self, images: List[np.ndarray],
                        preprocessing_config: Dict[str, Any] = None) -> List[TaskResult]:
        """Preprocess a batch of images."""
        results = []
        
        for i, image in enumerate(images):
            logger.info(f"Processing image {i+1}/{len(images)}")
            result = self.preprocess_for_avatar_generation(image, preprocessing_config)
            result.metadata['batch_index'] = i
            results.append(result)
        
        return results
    
    def preprocess_from_file(self, image_path: str, 
                           output_path: Optional[str] = None,
                           preprocessing_config: Dict[str, Any] = None) -> TaskResult:
        """Preprocess image from file path."""
        try:
            # Load image
            image = load_image(image_path)
            
            # Preprocess
            result = self.preprocess_for_avatar_generation(image, preprocessing_config)
            
            if result.success and output_path:
                # Save preprocessed image
                if 'denormalized' in result.data:
                    save_image(result.data['denormalized'], output_path)
                else:
                    save_image(result.data['image'], output_path)
                
                result.metadata['input_path'] = image_path
                result.metadata['output_path'] = output_path
            
            return result
            
        except Exception as e:
            logger.error(f"Error preprocessing file {image_path}: {str(e)}")
            return TaskResult(
                success=False,
                error=str(e)
            )
    
    def _get_default_preprocessing_config(self) -> Dict[str, Any]:
        """Get default preprocessing configuration."""
        return {
            'crop_face': True,
            'face_padding': 0.3,
            'resize': True,
            'maintain_aspect': True,
            'enhance': True,
            'enhancement_params': {
                'brightness': 1.05,
                'contrast': 1.1,
                'saturation': 1.05
            },
            'denoise': False,
            'denoise_kernel_size': 3,
            'denoise_sigma': 0.5,
            'normalize': True
        }
    
    def _assess_image_quality(self, image: np.ndarray) -> Dict[str, float]:
        """Assess image quality metrics."""
        try:
            import cv2
            
            # Convert to grayscale for some metrics
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            # Brightness
            brightness = np.mean(gray) / 255.0
            
            # Contrast (standard deviation)
            contrast = np.std(gray) / 255.0
            
            # Sharpness (Laplacian variance)
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            sharpness = laplacian.var() / 10000.0  # Normalize
            
            # Noise estimation (using high-frequency content)
            noise_estimate = np.mean(np.abs(laplacian)) / 255.0
            
            return {
                'brightness': float(brightness),
                'contrast': float(contrast),
                'sharpness': float(min(sharpness, 1.0)),  # Cap at 1.0
                'noise_estimate': float(noise_estimate)
            }
            
        except Exception as e:
            logger.warning(f"Error assessing image quality: {str(e)}")
            return {
                'brightness': 0.5,
                'contrast': 0.5,
                'sharpness': 0.5,
                'noise_estimate': 0.1
            }
    
    def create_preprocessing_report(self, results: List[TaskResult]) -> Dict[str, Any]:
        """Create a summary report of preprocessing results."""
        successful_results = [r for r in results if r.success]
        failed_results = [r for r in results if not r.success]
        
        if not successful_results:
            return {
                'total_images': len(results),
                'successful': 0,
                'failed': len(failed_results),
                'success_rate': 0.0,
                'errors': [r.error for r in failed_results]
            }
        
        # Aggregate quality metrics
        quality_metrics = []
        for result in successful_results:
            if 'quality_metrics' in result.metadata:
                quality_metrics.append(result.metadata['quality_metrics'])
        
        avg_quality = {}
        if quality_metrics:
            for metric in quality_metrics[0].keys():
                values = [qm[metric] for qm in quality_metrics]
                avg_quality[f'avg_{metric}'] = np.mean(values)
                avg_quality[f'std_{metric}'] = np.std(values)
        
        report = {
            'total_images': len(results),
            'successful': len(successful_results),
            'failed': len(failed_results),
            'success_rate': len(successful_results) / len(results),
            'average_quality_metrics': avg_quality,
            'preprocessing_steps_used': successful_results[0].metadata.get('preprocessing_steps', []),
            'target_size': self.target_size
        }
        
        if failed_results:
            report['sample_errors'] = [r.error for r in failed_results[:5]]  # First 5 errors
        
        return report


class DataAugmentation:
    """Data augmentation techniques for training data."""
    
    @staticmethod
    def random_rotation(image: np.ndarray, max_angle: float = 15.0) -> np.ndarray:
        """Apply random rotation to image."""
        import cv2
        
        height, width = image.shape[:2]
        center = (width // 2, height // 2)
        
        angle = np.random.uniform(-max_angle, max_angle)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        rotated = cv2.warpAffine(image, rotation_matrix, (width, height))
        return rotated
    
    @staticmethod
    def random_brightness(image: np.ndarray, brightness_range: Tuple[float, float] = (0.8, 1.2)) -> np.ndarray:
        """Apply random brightness adjustment."""
        brightness_factor = np.random.uniform(*brightness_range)
        adjusted = enhance_image(image, brightness=brightness_factor)
        return adjusted
    
    @staticmethod
    def random_contrast(image: np.ndarray, contrast_range: Tuple[float, float] = (0.8, 1.2)) -> np.ndarray:
        """Apply random contrast adjustment."""
        contrast_factor = np.random.uniform(*contrast_range)
        adjusted = enhance_image(image, contrast=contrast_factor)
        return adjusted
    
    @staticmethod
    def random_flip(image: np.ndarray, probability: float = 0.5) -> np.ndarray:
        """Apply random horizontal flip."""
        if np.random.random() < probability:
            return np.fliplr(image)
        return image
    
    @classmethod
    def apply_augmentations(cls, image: np.ndarray, 
                          augmentation_config: Dict[str, Any] = None) -> np.ndarray:
        """Apply multiple random augmentations."""
        config = augmentation_config or {}
        
        augmented = image.copy()
        
        if config.get('rotation', False):
            max_angle = config.get('max_rotation_angle', 15.0)
            augmented = cls.random_rotation(augmented, max_angle)
        
        if config.get('brightness', False):
            brightness_range = config.get('brightness_range', (0.8, 1.2))
            augmented = cls.random_brightness(augmented, brightness_range)
        
        if config.get('contrast', False):
            contrast_range = config.get('contrast_range', (0.8, 1.2))
            augmented = cls.random_contrast(augmented, contrast_range)
        
        if config.get('flip', False):
            flip_probability = config.get('flip_probability', 0.5)
            augmented = cls.random_flip(augmented, flip_probability)
        
        return augmented
'''

with open("animated-avatar-project/src/preprocessing/image_preprocessor.py", "w") as f:
    f.write(image_preprocessor_content.strip())

print("Created src/preprocessing/image_preprocessor.py")
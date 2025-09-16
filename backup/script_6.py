# Create src/utils/image_utils.py
image_utils_content = '''
"""
Image processing utilities for the animated avatar project.
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance
from typing import Tuple, List, Optional, Union
import logging

logger = logging.getLogger(__name__)


def load_image(image_path: str) -> np.ndarray:
    """Load image from file path."""
    try:
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    except Exception as e:
        logger.error(f"Error loading image {image_path}: {str(e)}")
        raise


def save_image(image: np.ndarray, output_path: str) -> None:
    """Save image to file path."""
    try:
        if image.shape[2] == 3:  # RGB
            image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            image_bgr = image
        
        cv2.imwrite(output_path, image_bgr)
        logger.info(f"Image saved to {output_path}")
    except Exception as e:
        logger.error(f"Error saving image to {output_path}: {str(e)}")
        raise


def resize_image(image: np.ndarray, target_size: Tuple[int, int], 
                maintain_aspect: bool = True) -> np.ndarray:
    """Resize image to target size."""
    height, width = image.shape[:2]
    target_width, target_height = target_size
    
    if maintain_aspect:
        # Calculate scaling factor to maintain aspect ratio
        scale_x = target_width / width
        scale_y = target_height / height
        scale = min(scale_x, scale_y)
        
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        # Resize image
        resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
        
        # Create canvas and center the image
        canvas = np.zeros((target_height, target_width, image.shape[2]), dtype=image.dtype)
        
        # Calculate centering offsets
        y_offset = (target_height - new_height) // 2
        x_offset = (target_width - new_width) // 2
        
        canvas[y_offset:y_offset + new_height, x_offset:x_offset + new_width] = resized
        
        return canvas
    else:
        return cv2.resize(image, target_size, interpolation=cv2.INTER_LANCZOS4)


def crop_image(image: np.ndarray, bbox: Tuple[int, int, int, int], 
               padding: float = 0.1) -> np.ndarray:
    """Crop image with bounding box and optional padding."""
    height, width = image.shape[:2]
    x1, y1, x2, y2 = bbox
    
    # Add padding
    if padding > 0:
        box_width = x2 - x1
        box_height = y2 - y1
        
        pad_x = int(box_width * padding)
        pad_y = int(box_height * padding)
        
        x1 = max(0, x1 - pad_x)
        y1 = max(0, y1 - pad_y)
        x2 = min(width, x2 + pad_x)
        y2 = min(height, y2 + pad_y)
    
    return image[y1:y2, x1:x2]


def enhance_image(image: np.ndarray, brightness: float = 1.0, 
                 contrast: float = 1.0, saturation: float = 1.0) -> np.ndarray:
    """Enhance image with brightness, contrast, and saturation adjustments."""
    # Convert to PIL for enhancement
    pil_image = Image.fromarray(image.astype(np.uint8))
    
    # Apply enhancements
    if brightness != 1.0:
        enhancer = ImageEnhance.Brightness(pil_image)
        pil_image = enhancer.enhance(brightness)
    
    if contrast != 1.0:
        enhancer = ImageEnhance.Contrast(pil_image)
        pil_image = enhancer.enhance(contrast)
    
    if saturation != 1.0:
        enhancer = ImageEnhance.Color(pil_image)
        pil_image = enhancer.enhance(saturation)
    
    return np.array(pil_image)


def normalize_image(image: np.ndarray) -> np.ndarray:
    """Normalize image to [0, 1] range."""
    return image.astype(np.float32) / 255.0


def denormalize_image(image: np.ndarray) -> np.ndarray:
    """Denormalize image from [0, 1] to [0, 255] range."""
    return (image * 255).astype(np.uint8)


def apply_gaussian_blur(image: np.ndarray, kernel_size: int = 5, 
                       sigma: float = 1.0) -> np.ndarray:
    """Apply Gaussian blur to image."""
    return cv2.GaussianBlur(image, (kernel_size, kernel_size), sigma)


def detect_face_landmarks(image: np.ndarray, face_bbox: Tuple[int, int, int, int]) -> Optional[np.ndarray]:
    """Detect facial landmarks in the given face region."""
    # This is a placeholder - in practice you would use a library like dlib or mediapipe
    # For now, return basic landmark points
    x1, y1, x2, y2 = face_bbox
    center_x = (x1 + x2) // 2
    center_y = (y1 + y2) // 2
    
    # Basic landmark approximation
    landmarks = np.array([
        [center_x, center_y - 20],  # Nose
        [center_x - 15, center_y - 10],  # Left eye
        [center_x + 15, center_y - 10],  # Right eye
        [center_x - 10, center_y + 15],  # Left mouth corner
        [center_x + 10, center_y + 15],  # Right mouth corner
    ])
    
    return landmarks


def create_image_grid(images: List[np.ndarray], grid_size: Tuple[int, int] = None) -> np.ndarray:
    """Create a grid of images."""
    if not images:
        raise ValueError("No images provided")
    
    num_images = len(images)
    
    if grid_size is None:
        # Auto-determine grid size
        cols = int(np.ceil(np.sqrt(num_images)))
        rows = int(np.ceil(num_images / cols))
        grid_size = (rows, cols)
    
    rows, cols = grid_size
    
    # Get dimensions from first image
    img_height, img_width = images[0].shape[:2]
    channels = images[0].shape[2] if len(images[0].shape) == 3 else 1
    
    # Create grid canvas
    grid_height = rows * img_height
    grid_width = cols * img_width
    
    if channels == 1:
        grid = np.zeros((grid_height, grid_width), dtype=images[0].dtype)
    else:
        grid = np.zeros((grid_height, grid_width, channels), dtype=images[0].dtype)
    
    # Place images in grid
    for idx, img in enumerate(images):
        if idx >= rows * cols:
            break
            
        row = idx // cols
        col = idx % cols
        
        y_start = row * img_height
        y_end = y_start + img_height
        x_start = col * img_width
        x_end = x_start + img_width
        
        # Resize image if necessary
        if img.shape[:2] != (img_height, img_width):
            img = cv2.resize(img, (img_width, img_height))
        
        grid[y_start:y_end, x_start:x_end] = img
    
    return grid
'''

with open("animated-avatar-project/src/utils/image_utils.py", "w") as f:
    f.write(image_utils_content.strip())

print("Created src/utils/image_utils.py")
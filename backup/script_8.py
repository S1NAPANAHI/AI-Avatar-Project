# Create src/preprocessing/__init__.py
preprocessing_init_content = '''
"""
Preprocessing module for the animated avatar project.
Handles face detection, cropping, and image preparation.
"""

from .crop_face import FaceDetector, FaceCropper
from .image_preprocessor import ImagePreprocessor

__all__ = ['FaceDetector', 'FaceCropper', 'ImagePreprocessor']
'''

with open("animated-avatar-project/src/preprocessing/__init__.py", "w") as f:
    f.write(preprocessing_init_content.strip())

# Create src/preprocessing/crop_face.py
crop_face_content = '''
"""
Face detection and cropping functionality for avatar generation.
"""

import cv2
import numpy as np
import face_recognition
from typing import List, Tuple, Optional, Dict
import logging
from pathlib import Path

from ..utils.image_utils import resize_image, crop_image, enhance_image
from ..utils.helpers import TaskResult
from ..config import settings

logger = logging.getLogger(__name__)


class FaceDetector:
    """Face detection using multiple methods for robustness."""
    
    def __init__(self, confidence_threshold: float = None):
        self.confidence_threshold = confidence_threshold or settings.face_detection_confidence
        
        # Initialize OpenCV face detector
        self.cv_face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Try to load DNN face detector if available
        try:
            self.dnn_net = cv2.dnn.readNetFromTensorflow(
                'opencv_face_detector_uint8.pb',
                'opencv_face_detector.pbtxt'
            )
            self.use_dnn = True
        except:
            self.dnn_net = None
            self.use_dnn = False
            logger.warning("DNN face detector not available, using Haar cascades only")
    
    def detect_faces_opencv(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect faces using OpenCV Haar cascades."""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        faces = self.cv_face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
        )
        
        # Convert from (x, y, w, h) to (x1, y1, x2, y2)
        face_boxes = []
        for (x, y, w, h) in faces:
            face_boxes.append((x, y, x + w, y + h))
        
        return face_boxes
    
    def detect_faces_dnn(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect faces using DNN model."""
        if not self.use_dnn:
            return []
        
        height, width = image.shape[:2]
        
        # Create blob from image
        blob = cv2.dnn.blobFromImage(image, 1.0, (300, 300), [104, 117, 123])
        self.dnn_net.setInput(blob)
        detections = self.dnn_net.forward()
        
        face_boxes = []
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            
            if confidence > self.confidence_threshold:
                x1 = int(detections[0, 0, i, 3] * width)
                y1 = int(detections[0, 0, i, 4] * height)
                x2 = int(detections[0, 0, i, 5] * width)
                y2 = int(detections[0, 0, i, 6] * height)
                
                face_boxes.append((x1, y1, x2, y2))
        
        return face_boxes
    
    def detect_faces_face_recognition(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect faces using face_recognition library."""
        try:
            # face_recognition expects RGB format
            face_locations = face_recognition.face_locations(image)
            
            # Convert from (top, right, bottom, left) to (x1, y1, x2, y2)
            face_boxes = []
            for (top, right, bottom, left) in face_locations:
                face_boxes.append((left, top, right, bottom))
            
            return face_boxes
        except Exception as e:
            logger.error(f"Error in face_recognition detection: {str(e)}")
            return []
    
    def detect_faces(self, image: np.ndarray, method: str = 'auto') -> List[Dict]:
        """
        Detect faces using specified method or automatically choose best.
        
        Args:
            image: Input image in RGB format
            method: Detection method ('opencv', 'dnn', 'face_recognition', 'auto')
        
        Returns:
            List of face detection results with bounding boxes and confidence
        """
        faces = []
        
        if method == 'auto':
            # Try multiple methods and combine results
            methods = ['face_recognition', 'dnn', 'opencv']
            all_detections = []
            
            for m in methods:
                try:
                    if m == 'opencv':
                        boxes = self.detect_faces_opencv(image)
                    elif m == 'dnn' and self.use_dnn:
                        boxes = self.detect_faces_dnn(image)
                    elif m == 'face_recognition':
                        boxes = self.detect_faces_face_recognition(image)
                    else:
                        continue
                    
                    for box in boxes:
                        all_detections.append({
                            'bbox': box,
                            'method': m,
                            'confidence': 0.8  # Default confidence
                        })
                except Exception as e:
                    logger.error(f"Error in {m} detection: {str(e)}")
                    continue
            
            # Remove duplicates and select best detections
            faces = self._filter_overlapping_faces(all_detections)
            
        else:
            # Use specific method
            try:
                if method == 'opencv':
                    boxes = self.detect_faces_opencv(image)
                elif method == 'dnn':
                    boxes = self.detect_faces_dnn(image)
                elif method == 'face_recognition':
                    boxes = self.detect_faces_face_recognition(image)
                else:
                    raise ValueError(f"Unknown detection method: {method}")
                
                faces = [{'bbox': box, 'method': method, 'confidence': 0.8} for box in boxes]
                
            except Exception as e:
                logger.error(f"Error in {method} detection: {str(e)}")
                return []
        
        logger.info(f"Detected {len(faces)} faces using method: {method}")
        return faces
    
    def _filter_overlapping_faces(self, detections: List[Dict], 
                                 overlap_threshold: float = 0.3) -> List[Dict]:
        """Filter overlapping face detections."""
        if not detections:
            return []
        
        # Sort by confidence
        detections.sort(key=lambda x: x['confidence'], reverse=True)
        
        filtered = []
        for detection in detections:
            bbox = detection['bbox']
            
            # Check overlap with already filtered detections
            overlaps = False
            for filtered_detection in filtered:
                if self._calculate_overlap(bbox, filtered_detection['bbox']) > overlap_threshold:
                    overlaps = True
                    break
            
            if not overlaps:
                filtered.append(detection)
        
        return filtered
    
    def _calculate_overlap(self, bbox1: Tuple[int, int, int, int], 
                          bbox2: Tuple[int, int, int, int]) -> float:
        """Calculate IoU overlap between two bounding boxes."""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # Calculate intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i <= x1_i or y2_i <= y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Calculate union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0


class FaceCropper:
    """Face cropping and alignment for avatar generation."""
    
    def __init__(self, output_size: Tuple[int, int] = None):
        self.output_size = output_size or settings.avatar_output_size
        self.detector = FaceDetector()
    
    def crop_face_from_image(self, image: np.ndarray, 
                           face_bbox: Optional[Tuple[int, int, int, int]] = None,
                           padding: float = 0.3) -> TaskResult:
        """
        Crop face from image with optional face detection.
        
        Args:
            image: Input image in RGB format
            face_bbox: Optional face bounding box, if None will detect automatically
            padding: Padding around face as fraction of face size
        
        Returns:
            TaskResult with cropped face image
        """
        try:
            if face_bbox is None:
                # Detect faces automatically
                faces = self.detector.detect_faces(image)
                
                if not faces:
                    return TaskResult(
                        success=False,
                        error="No faces detected in image"
                    )
                
                # Use the largest face
                largest_face = max(faces, key=lambda f: self._get_bbox_area(f['bbox']))
                face_bbox = largest_face['bbox']
                
                logger.info(f"Auto-detected face at bbox: {face_bbox}")
            
            # Crop face with padding
            cropped_face = crop_image(image, face_bbox, padding=padding)
            
            # Resize to target size
            resized_face = resize_image(cropped_face, self.output_size, maintain_aspect=True)
            
            # Enhance image quality
            enhanced_face = enhance_image(resized_face, brightness=1.05, contrast=1.1)
            
            metadata = {
                'original_bbox': face_bbox,
                'padding': padding,
                'output_size': self.output_size,
                'face_area': self._get_bbox_area(face_bbox)
            }
            
            return TaskResult(
                success=True,
                data=enhanced_face,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error cropping face: {str(e)}")
            return TaskResult(
                success=False,
                error=str(e)
            )
    
    def crop_multiple_faces(self, image: np.ndarray, 
                           padding: float = 0.3) -> List[TaskResult]:
        """Crop all detected faces from image."""
        faces = self.detector.detect_faces(image)
        
        results = []
        for i, face in enumerate(faces):
            result = self.crop_face_from_image(
                image, face['bbox'], padding=padding
            )
            
            if result.success:
                result.metadata['face_index'] = i
                result.metadata['detection_method'] = face['method']
                result.metadata['detection_confidence'] = face['confidence']
            
            results.append(result)
        
        return results
    
    def _get_bbox_area(self, bbox: Tuple[int, int, int, int]) -> int:
        """Calculate area of bounding box."""
        x1, y1, x2, y2 = bbox
        return (x2 - x1) * (y2 - y1)
    
    def process_image_file(self, image_path: str, 
                          output_path: Optional[str] = None) -> TaskResult:
        """Process image file and save cropped face."""
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                return TaskResult(
                    success=False,
                    error=f"Could not load image: {image_path}"
                )
            
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Crop face
            result = self.crop_face_from_image(image_rgb)
            
            if result.success and output_path:
                # Save cropped face
                from ..utils.image_utils import save_image
                save_image(result.data, output_path)
                result.metadata['output_path'] = output_path
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing image file {image_path}: {str(e)}")
            return TaskResult(
                success=False,
                error=str(e)
            )
'''

with open("animated-avatar-project/src/preprocessing/crop_face.py", "w") as f:
    f.write(crop_face_content.strip())

print("Created src/preprocessing/__init__.py and src/preprocessing/crop_face.py")
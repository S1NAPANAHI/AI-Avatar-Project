# Create src/webapp/api/endpoints.py
endpoints_content = '''
"""
API endpoints and service classes for the animated avatar project.
"""

import asyncio
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import logging
import numpy as np
from concurrent.futures import ThreadPoolExecutor

from ...avatar_generation.generate_avatar import StableDiffusionAvatarGenerator
from ...animation.avatar_animator import AvatarAnimator
from ...preprocessing.image_preprocessor import ImagePreprocessor
from ...utils.image_utils import load_image, save_image
from ...utils.helpers import TaskResult, generate_unique_id, sanitize_filename
from ...config import settings

logger = logging.getLogger(__name__)

# Thread pool for CPU-intensive tasks
executor = ThreadPoolExecutor(max_workers=4)


# Request Models
class AvatarGenerationRequest(BaseModel):
    """Request model for avatar generation."""
    image_path: str
    style: str = "realistic"
    custom_prompt: Optional[str] = None
    strength: float = Field(default=0.8, ge=0.1, le=1.0)
    guidance_scale: float = Field(default=7.5, ge=1.0, le=20.0)
    num_inference_steps: int = Field(default=20, ge=10, le=50)
    seed: Optional[int] = None
    preprocess: bool = True


class AnimationRequest(BaseModel):
    """Request model for avatar animation."""
    avatar_path: str
    audio_path: Optional[str] = None
    animation_type: str = "talking"  # talking, gif, expression
    expression_style: str = "natural"
    include_expressions: bool = True
    duration: Optional[float] = None
    gif_type: Optional[str] = "idle"  # idle, blink, nod
    output_format: str = "mp4"  # mp4, gif


class BatchProcessRequest(BaseModel):
    """Request model for batch processing."""
    image_paths: List[str]
    style: str = "realistic"
    audio_paths: Optional[List[str]] = None
    animation_type: str = "avatar_only"  # avatar_only, talking
    batch_size: int = Field(default=4, ge=1, le=10)


class TaskStatus(BaseModel):
    """Task status model."""
    task_id: str
    status: str  # pending, processing, completed, failed
    progress: float = 0.0
    message: str = ""
    result: Optional[Dict] = None
    created_at: datetime
    updated_at: datetime


# Service Classes
class AvatarService:
    """Service for avatar generation operations."""
    
    def __init__(self):
        self.generator = None
        self.preprocessor = ImagePreprocessor()
        self.task_cache: Dict[str, TaskStatus] = {}
    
    async def initialize(self):
        """Initialize the avatar generator."""
        try:
            logger.info("Initializing avatar generation service...")
            self.generator = StableDiffusionAvatarGenerator()
            
            # Load models in thread pool to avoid blocking
            load_result = await asyncio.get_event_loop().run_in_executor(
                executor, self.generator.load_models
            )
            
            if not load_result.success:
                logger.error(f"Failed to load models: {load_result.error}")
                raise RuntimeError(load_result.error)
            
            logger.info("Avatar service initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing avatar service: {str(e)}")
            raise
    
    async def generate_avatar(self, request: AvatarGenerationRequest) -> Dict[str, Any]:
        """Generate avatar from request."""
        task_id = generate_unique_id()
        
        try:
            # Create task status
            task_status = TaskStatus(
                task_id=task_id,
                status="processing",
                message="Loading and preprocessing image...",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            self.task_cache[task_id] = task_status
            
            # Load and preprocess image
            image_path = Path(request.image_path)
            if not image_path.exists():
                raise FileNotFoundError(f"Image not found: {request.image_path}")
            
            # Run preprocessing in thread pool
            def preprocess_image():
                image = load_image(str(image_path))
                if request.preprocess:
                    result = self.preprocessor.preprocess_for_avatar_generation(image)
                    if not result.success:
                        raise RuntimeError(f"Preprocessing failed: {result.error}")
                    return result.data['denormalized']
                return image
            
            processed_image = await asyncio.get_event_loop().run_in_executor(
                executor, preprocess_image
            )
            
            # Update task status
            task_status.progress = 0.3
            task_status.message = "Generating avatar..."
            task_status.updated_at = datetime.now()
            
            # Generate avatar
            def generate():
                return self.generator.generate_avatar(
                    input_image=processed_image,
                    style=request.style,
                    custom_prompt=request.custom_prompt,
                    strength=request.strength,
                    guidance_scale=request.guidance_scale,
                    num_inference_steps=request.num_inference_steps,
                    seed=request.seed
                )
            
            generation_result = await asyncio.get_event_loop().run_in_executor(
                executor, generate
            )
            
            if not generation_result.success:
                task_status.status = "failed"
                task_status.message = generation_result.error
                task_status.updated_at = datetime.now()
                
                return {
                    "success": False,
                    "error": generation_result.error,
                    "task_id": task_id
                }
            
            # Save generated avatar
            avatar_id = generation_result.metadata['avatar_id']
            output_filename = f"avatar_{avatar_id}_{request.style}.png"
            output_path = settings.output_dir / output_filename
            
            def save_avatar():
                save_image(generation_result.data, str(output_path))
            
            await asyncio.get_event_loop().run_in_executor(executor, save_avatar)
            
            # Update task status
            task_status.status = "completed"
            task_status.progress = 1.0
            task_status.message = "Avatar generated successfully"
            task_status.updated_at = datetime.now()
            task_status.result = {
                "avatar_path": str(output_path),
                "filename": output_filename,
                "metadata": generation_result.metadata
            }
            
            logger.info(f"Avatar generated successfully: {output_filename}")
            
            return {
                "success": True,
                "task_id": task_id,
                "avatar_path": str(output_path),
                "filename": output_filename,
                "download_url": f"/api/download/avatar/{output_filename}",
                "metadata": generation_result.metadata
            }
            
        except Exception as e:
            logger.error(f"Error generating avatar: {str(e)}")
            
            if task_id in self.task_cache:
                task_status = self.task_cache[task_id]
                task_status.status = "failed"
                task_status.message = str(e)
                task_status.updated_at = datetime.now()
            
            return {
                "success": False,
                "error": str(e),
                "task_id": task_id
            }
    
    async def batch_process_avatars(self, request: BatchProcessRequest) -> Dict[str, Any]:
        """Process multiple avatars in batch."""
        task_id = generate_unique_id()
        
        try:
            # Create task status
            task_status = TaskStatus(
                task_id=task_id,
                status="processing",
                message="Starting batch processing...",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            self.task_cache[task_id] = task_status
            
            results = []
            total_images = len(request.image_paths)
            
            for i, image_path in enumerate(request.image_paths):
                # Update progress
                progress = (i / total_images) * 0.8  # Reserve 20% for final processing
                task_status.progress = progress
                task_status.message = f"Processing image {i+1}/{total_images}"
                task_status.updated_at = datetime.now()
                
                # Create individual avatar request
                avatar_request = AvatarGenerationRequest(
                    image_path=image_path,
                    style=request.style,
                    preprocess=True
                )
                
                # Generate avatar
                result = await self.generate_avatar(avatar_request)
                results.append({
                    "index": i,
                    "image_path": image_path,
                    "result": result
                })
                
                # Add small delay to prevent overwhelming the system
                await asyncio.sleep(0.1)
            
            # Final processing
            task_status.progress = 1.0
            task_status.status = "completed"
            task_status.message = f"Batch processing completed: {total_images} avatars"
            task_status.updated_at = datetime.now()
            task_status.result = {
                "results": results,
                "total_processed": total_images,
                "successful": len([r for r in results if r["result"]["success"]]),
                "failed": len([r for r in results if not r["result"]["success"]])
            }
            
            return {
                "success": True,
                "task_id": task_id,
                "results": results,
                "summary": {
                    "total_processed": total_images,
                    "successful": task_status.result["successful"],
                    "failed": task_status.result["failed"]
                }
            }
            
        except Exception as e:
            logger.error(f"Error in batch processing: {str(e)}")
            
            if task_id in self.task_cache:
                task_status = self.task_cache[task_id]
                task_status.status = "failed"
                task_status.message = str(e)
                task_status.updated_at = datetime.now()
            
            return {
                "success": False,
                "error": str(e),
                "task_id": task_id
            }
    
    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get task status."""
        if task_id not in self.task_cache:
            return {
                "success": False,
                "error": "Task not found"
            }
        
        task_status = self.task_cache[task_id]
        return {
            "success": True,
            "task_id": task_id,
            "status": task_status.status,
            "progress": task_status.progress,
            "message": task_status.message,
            "result": task_status.result,
            "created_at": task_status.created_at.isoformat(),
            "updated_at": task_status.updated_at.isoformat()
        }
    
    async def cleanup(self):
        """Cleanup service resources."""
        if self.generator:
            self.generator.cleanup_memory()


class AnimationService:
    """Service for avatar animation operations."""
    
    def __init__(self):
        self.animator = None
        self.task_cache: Dict[str, TaskStatus] = {}
    
    async def initialize(self):
        """Initialize the animation service."""
        try:
            logger.info("Initializing animation service...")
            self.animator = AvatarAnimator()
            logger.info("Animation service initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing animation service: {str(e)}")
            raise
    
    async def create_animated_avatar(self, request: AnimationRequest) -> Dict[str, Any]:
        """Create animated avatar from request."""
        task_id = generate_unique_id()
        
        try:
            # Create task status
            task_status = TaskStatus(
                task_id=task_id,
                status="processing",
                message="Loading avatar image...",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            self.task_cache[task_id] = task_status
            
            # Load avatar image
            avatar_path = Path(request.avatar_path)
            if not avatar_path.exists():
                raise FileNotFoundError(f"Avatar not found: {request.avatar_path}")
            
            avatar_image = await asyncio.get_event_loop().run_in_executor(
                executor, load_image, str(avatar_path)
            )
            
            # Update progress
            task_status.progress = 0.1
            task_status.message = "Creating animation..."
            task_status.updated_at = datetime.now()
            
            # Generate animation based on type
            if request.animation_type == "talking" and request.audio_path:
                result = await self._create_talking_animation(
                    avatar_image, request, task_status
                )
            elif request.animation_type == "gif":
                result = await self._create_gif_animation(
                    avatar_image, request, task_status
                )
            elif request.animation_type == "expression":
                result = await self._create_expression_animation(
                    avatar_image, request, task_status
                )
            else:
                raise ValueError(f"Unknown animation type: {request.animation_type}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error creating animated avatar: {str(e)}")
            
            if task_id in self.task_cache:
                task_status = self.task_cache[task_id]
                task_status.status = "failed"
                task_status.message = str(e)
                task_status.updated_at = datetime.now()
            
            return {
                "success": False,
                "error": str(e),
                "task_id": task_id
            }
    
    async def _create_talking_animation(self, avatar_image: np.ndarray,
                                       request: AnimationRequest,
                                       task_status: TaskStatus) -> Dict[str, Any]:
        """Create talking avatar animation."""
        def create_animation():
            return self.animator.create_talking_avatar(
                avatar_image=avatar_image,
                audio_file=request.audio_path,
                expression_style=request.expression_style,
                include_expressions=request.include_expressions
            )
        
        task_status.message = "Generating lip-sync animation..."
        animation_result = await asyncio.get_event_loop().run_in_executor(
            executor, create_animation
        )
        
        if not animation_result.success:
            task_status.status = "failed"
            task_status.message = animation_result.error
            task_status.updated_at = datetime.now()
            
            return {
                "success": False,
                "error": animation_result.error,
                "task_id": task_status.task_id
            }
        
        # Save video
        output_filename = f"talking_avatar_{task_status.task_id}.{request.output_format}"
        output_path = settings.output_dir / output_filename
        
        task_status.progress = 0.8
        task_status.message = "Saving video..."
        task_status.updated_at = datetime.now()
        
        def save_video():
            from ...utils.video_utils import save_video
            save_video(animation_result.data, str(output_path), fps=settings.video_fps)
        
        await asyncio.get_event_loop().run_in_executor(executor, save_video)
        
        # Complete task
        task_status.status = "completed"
        task_status.progress = 1.0
        task_status.message = "Animation created successfully"
        task_status.updated_at = datetime.now()
        task_status.result = {
            "video_path": str(output_path),
            "filename": output_filename,
            "metadata": animation_result.metadata
        }
        
        return {
            "success": True,
            "task_id": task_status.task_id,
            "video_path": str(output_path),
            "filename": output_filename,
            "download_url": f"/api/download/video/{output_filename}",
            "metadata": animation_result.metadata
        }
    
    async def _create_gif_animation(self, avatar_image: np.ndarray,
                                   request: AnimationRequest,
                                   task_status: TaskStatus) -> Dict[str, Any]:
        """Create GIF animation."""
        duration = request.duration or 3.0
        
        def create_gif():
            return self.animator.create_animated_avatar_gif(
                avatar_image=avatar_image,
                animation_type=request.gif_type or "idle",
                duration=duration
            )
        
        task_status.message = "Creating GIF animation..."
        gif_result = await asyncio.get_event_loop().run_in_executor(
            executor, create_gif
        )
        
        if not gif_result.success:
            task_status.status = "failed"
            task_status.message = gif_result.error
            task_status.updated_at = datetime.now()
            
            return {
                "success": False,
                "error": gif_result.error,
                "task_id": task_status.task_id
            }
        
        # Save GIF
        output_filename = f"avatar_gif_{task_status.task_id}.gif"
        output_path = settings.output_dir / output_filename
        
        task_status.progress = 0.8
        task_status.message = "Saving GIF..."
        task_status.updated_at = datetime.now()
        
        def save_gif():
            from ...utils.video_utils import create_gif_from_frames
            create_gif_from_frames(gif_result.data, str(output_path), duration=1.0/15)
        
        await asyncio.get_event_loop().run_in_executor(executor, save_gif)
        
        # Complete task
        task_status.status = "completed"
        task_status.progress = 1.0
        task_status.message = "GIF created successfully"
        task_status.updated_at = datetime.now()
        task_status.result = {
            "gif_path": str(output_path),
            "filename": output_filename,
            "metadata": gif_result.metadata
        }
        
        return {
            "success": True,
            "task_id": task_status.task_id,
            "gif_path": str(output_path),
            "filename": output_filename,
            "download_url": f"/api/download/gif/{output_filename}",
            "metadata": gif_result.metadata
        }
    
    async def _create_expression_animation(self, avatar_image: np.ndarray,
                                          request: AnimationRequest,
                                          task_status: TaskStatus) -> Dict[str, Any]:
        """Create expression-only animation."""
        # This would create expression animations without audio
        # Implementation similar to above methods
        pass
    
    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get animation task status."""
        if task_id not in self.task_cache:
            return {
                "success": False,
                "error": "Task not found"
            }
        
        task_status = self.task_cache[task_id]
        return {
            "success": True,
            "task_id": task_id,
            "status": task_status.status,
            "progress": task_status.progress,
            "message": task_status.message,
            "result": task_status.result,
            "created_at": task_status.created_at.isoformat(),
            "updated_at": task_status.updated_at.isoformat()
        }
    
    async def cleanup(self):
        """Cleanup animation service resources."""
        pass


class FileService:
    """Service for file management operations."""
    
    @staticmethod
    async def cleanup_old_files(max_age_hours: int = 24):
        """Clean up old uploaded and generated files."""
        try:
            cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
            
            for directory in [settings.upload_dir, settings.output_dir]:
                for file_path in directory.glob("*"):
                    if file_path.is_file():
                        # Check file modification time
                        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if mtime < cutoff_time:
                            file_path.unlink()
                            logger.info(f"Cleaned up old file: {file_path.name}")
                            
        except Exception as e:
            logger.error(f"Error cleaning up old files: {str(e)}")


# Global service instances
avatar_service = AvatarService()
animation_service = AnimationService()
file_service = FileService()
'''

with open("animated-avatar-project/src/webapp/api/endpoints.py", "w") as f:
    f.write(endpoints_content.strip())

print("Created src/webapp/api/endpoints.py")
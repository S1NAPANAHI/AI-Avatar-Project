# Create src/webapp/api/__init__.py
webapp_api_init_content = '''
"""
Web API for the animated avatar project.
"""

from .endpoints import *
from .main import app

__all__ = ['app']
'''

with open("animated-avatar-project/src/webapp/api/__init__.py", "w") as f:
    f.write(webapp_api_init_content.strip())

# Create src/webapp/api/main.py
webapp_main_content = '''
"""
Main FastAPI application for the animated avatar project.
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
from pathlib import Path
import shutil
import uuid
import os

from ...config import settings
from ...utils.helpers import setup_logging, create_timestamp_filename, is_valid_image, is_valid_audio
from .endpoints import (
    AvatarGenerationRequest, AnimationRequest, BatchProcessRequest,
    avatar_service, animation_service, file_service
)

# Setup logging
setup_logging(settings.log_level, settings.log_file)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Animated Avatar API",
    description="AI-powered animated avatar generation from photos",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path("src/webapp/frontend/build")
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir / "static")), name="static")

# Ensure upload directories exist
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.output_dir.mkdir(parents=True, exist_ok=True)


@app.get("/")
async def root():
    """Serve the React frontend."""
    frontend_path = static_dir / "index.html"
    if frontend_path.exists():
        return FileResponse(str(frontend_path))
    return {"message": "Animated Avatar API is running! Visit /docs for API documentation."}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "gpu_available": settings.use_gpu
    }


@app.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """Upload and validate image file."""
    try:
        # Validate file type
        if not is_valid_image(file.filename):
            raise HTTPException(status_code=400, detail="Invalid image file format")
        
        # Validate file size
        if file.size > settings.max_file_size:
            raise HTTPException(status_code=400, detail="File size too large")
        
        # Save file
        file_id = str(uuid.uuid4())
        filename = create_timestamp_filename(file.filename, prefix="upload")
        file_path = settings.upload_dir / filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Image uploaded: {filename}")
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "file_path": str(file_path),
            "file_size": file.size
        }
        
    except Exception as e:
        logger.error(f"Error uploading image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload-audio")
async def upload_audio(file: UploadFile = File(...)):
    """Upload and validate audio file."""
    try:
        # Validate file type
        if not is_valid_audio(file.filename):
            raise HTTPException(status_code=400, detail="Invalid audio file format")
        
        # Validate file size
        if file.size > settings.max_file_size * 2:  # Allow larger audio files
            raise HTTPException(status_code=400, detail="File size too large")
        
        # Save file
        file_id = str(uuid.uuid4())
        filename = create_timestamp_filename(file.filename, prefix="audio")
        file_path = settings.upload_dir / filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Audio uploaded: {filename}")
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "file_path": str(file_path),
            "file_size": file.size
        }
        
    except Exception as e:
        logger.error(f"Error uploading audio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate-avatar")
async def generate_avatar(request: AvatarGenerationRequest, background_tasks: BackgroundTasks):
    """Generate avatar from uploaded image."""
    try:
        result = await avatar_service.generate_avatar(request)
        
        if result['success']:
            # Add background task for cleanup if needed
            background_tasks.add_task(file_service.cleanup_old_files)
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating avatar: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/animate-avatar")
async def animate_avatar(request: AnimationRequest, background_tasks: BackgroundTasks):
    """Create animated avatar with lip-sync and expressions."""
    try:
        result = await animation_service.create_animated_avatar(request)
        
        if result['success']:
            background_tasks.add_task(file_service.cleanup_old_files)
        
        return result
        
    except Exception as e:
        logger.error(f"Error animating avatar: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/batch-process")
async def batch_process(request: BatchProcessRequest, background_tasks: BackgroundTasks):
    """Batch process multiple avatars."""
    try:
        result = await avatar_service.batch_process_avatars(request)
        
        if result['success']:
            background_tasks.add_task(file_service.cleanup_old_files)
        
        return result
        
    except Exception as e:
        logger.error(f"Error in batch processing: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{file_type}/{filename}")
async def download_file(file_type: str, filename: str):
    """Download generated files."""
    try:
        if file_type not in ['avatar', 'video', 'gif']:
            raise HTTPException(status_code=400, detail="Invalid file type")
        
        file_path = settings.output_dir / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type='application/octet-stream'
        )
        
    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/status/{task_id}")
async def get_task_status(task_id: str):
    """Get status of background task."""
    try:
        status = await animation_service.get_task_status(task_id)
        return status
        
    except Exception as e:
        logger.error(f"Error getting task status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/styles")
async def get_available_styles():
    """Get available avatar styles and animation options."""
    try:
        from ...animation.avatar_animator import AvatarAnimator
        from ...avatar_generation.generate_avatar import StableDiffusionAvatarGenerator
        
        generator = StableDiffusionAvatarGenerator()
        animator = AvatarAnimator()
        
        return {
            "avatar_styles": generator.get_available_styles(),
            "animation_options": animator.get_animation_options()
        }
        
    except Exception as e:
        logger.error(f"Error getting styles: {str(e)}")
        return {
            "avatar_styles": ["realistic", "artistic", "cartoon"],
            "animation_options": {
                "expression_styles": ["natural", "enthusiastic", "calm"],
                "gif_animations": ["idle", "blink", "nod"]
            }
        }


@app.delete("/api/files/{filename}")
async def delete_file(filename: str):
    """Delete uploaded or generated file."""
    try:
        # Check both upload and output directories
        upload_path = settings.upload_dir / filename
        output_path = settings.output_dir / filename
        
        deleted = False
        
        if upload_path.exists():
            upload_path.unlink()
            deleted = True
        
        if output_path.exists():
            output_path.unlink()
            deleted = True
        
        if not deleted:
            raise HTTPException(status_code=404, detail="File not found")
        
        return {"success": True, "message": f"File {filename} deleted"}
        
    except Exception as e:
        logger.error(f"Error deleting file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting Animated Avatar API...")
    
    # Initialize services
    await avatar_service.initialize()
    await animation_service.initialize()
    
    logger.info("API started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Animated Avatar API...")
    
    # Cleanup services
    await avatar_service.cleanup()
    await animation_service.cleanup()
    
    logger.info("API shutdown complete")


def main():
    """Main entry point for running the API server."""
    import uvicorn
    
    uvicorn.run(
        "src.webapp.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    main()
'''

with open("animated-avatar-project/src/webapp/api/main.py", "w") as f:
    f.write(webapp_main_content.strip())

print("Created src/webapp/api/__init__.py and src/webapp/api/main.py")
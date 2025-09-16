# Create src/config.py
config_content = '''
"""
Configuration module for the animated avatar project.
Centralizes all configuration settings and environment variables.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    api_host: str = "localhost"
    api_port: int = 8000
    debug: bool = True
    
    # Model Configuration
    stable_diffusion_model: str = "runwayml/stable-diffusion-v1-5"
    lora_model_path: Optional[str] = "./models/trained/avatar_lora.safetensors"
    wav2lip_model_path: str = "./models/checkpoints/wav2lip_gan.pth"
    
    # File Storage
    upload_dir: Path = Path("./data/raw/uploaded_images")
    output_dir: Path = Path("./data/generated_avatars")
    processed_dir: Path = Path("./data/processed")
    max_file_size: int = 10485760  # 10MB
    
    # Redis Configuration
    redis_url: str = "redis://localhost:6379"
    
    # Security
    secret_key: str = "your-secret-key-change-this"
    access_token_expire_minutes: int = 30
    
    # GPU Configuration
    use_gpu: bool = True
    gpu_memory_fraction: float = 0.8
    
    # Processing Configuration
    face_detection_confidence: float = 0.6
    avatar_output_size: tuple = (512, 512)
    video_fps: int = 25
    audio_sample_rate: int = 16000
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Ensure directories exist
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.output_dir.mkdir(parents=True, exist_ok=True)
settings.processed_dir.mkdir(parents=True, exist_ok=True)
Path(settings.log_file).parent.mkdir(parents=True, exist_ok=True)
'''

with open("animated-avatar-project/src/config.py", "w") as f:
    f.write(config_content.strip())

# Create src/__init__.py
init_content = '''
"""
Animated Avatar Project

An AI-powered system for generating animated avatars from photos.
"""

__version__ = "1.0.0"
__author__ = "Your Name"
'''

with open("animated-avatar-project/src/__init__.py", "w") as f:
    f.write(init_content.strip())

print("Created src/config.py and src/__init__.py")
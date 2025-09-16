# Create scripts/download_models.py
download_models_content = '''
"""
Script to download pre-trained models for the animated avatar project.
"""

import os
import requests
import hashlib
from pathlib import Path
from tqdm import tqdm
import logging

from src.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Model download URLs and information
MODELS = {
    "wav2lip": {
        "url": "https://github.com/Rudrabha/Wav2Lip/releases/download/v1.0.0/wav2lip_gan.pth",
        "filename": "wav2lip_gan.pth",
        "md5": "d08a6b0c46db6e2e0e8b3b1c7e8c9d3e",  # Example hash
        "description": "Wav2Lip GAN model for lip-sync generation"
    },
    "face_detection": {
        "url": "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml",
        "filename": "haarcascade_frontalface_default.xml",
        "md5": "example_hash",
        "description": "OpenCV Haar cascade for face detection"
    }
}


def download_file(url: str, filepath: Path, expected_hash: str = None) -> bool:
    """Download file with progress bar and hash verification."""
    try:
        logger.info(f"Downloading {filepath.name}...")
        
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(filepath, 'wb') as f, tqdm(
            desc=filepath.name,
            total=total_size,
            unit='B',
            unit_scale=True,
            unit_divisor=1024,
        ) as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))
        
        # Verify hash if provided
        if expected_hash:
            actual_hash = get_file_hash(filepath)
            if actual_hash != expected_hash:
                logger.warning(f"Hash mismatch for {filepath.name}")
                return False
        
        logger.info(f"Successfully downloaded {filepath.name}")
        return True
        
    except Exception as e:
        logger.error(f"Error downloading {filepath.name}: {str(e)}")
        if filepath.exists():
            filepath.unlink()
        return False


def get_file_hash(filepath: Path) -> str:
    """Calculate MD5 hash of file."""
    hash_md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def download_all_models():
    """Download all required models."""
    models_dir = Path("models/checkpoints")
    models_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info("Starting model downloads...")
    
    for model_name, model_info in MODELS.items():
        filepath = models_dir / model_info["filename"]
        
        # Skip if file already exists
        if filepath.exists():
            logger.info(f"{model_info['filename']} already exists, skipping...")
            continue
        
        logger.info(f"Downloading {model_info['description']}")
        
        success = download_file(
            url=model_info["url"],
            filepath=filepath,
            expected_hash=model_info.get("md5")
        )
        
        if not success:
            logger.error(f"Failed to download {model_name}")
            return False
    
    logger.info("All models downloaded successfully!")
    return True


def check_model_availability():
    """Check which models are available locally."""
    models_dir = Path("models/checkpoints")
    
    print("\\nModel Availability Check:")
    print("-" * 50)
    
    for model_name, model_info in MODELS.items():
        filepath = models_dir / model_info["filename"]
        status = "✓ Available" if filepath.exists() else "✗ Missing"
        print(f"{model_name:20} | {status}")
        print(f"{'':20} | {model_info['description']}")
        print("-" * 50)


def setup_models():
    """Setup all required models and directories."""
    logger.info("Setting up animated avatar project models...")
    
    # Create necessary directories
    directories = [
        "models/checkpoints",
        "models/trained",
        "data/raw/uploaded_images",
        "data/processed",
        "data/generated_avatars"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")
    
    # Download models
    success = download_all_models()
    
    if success:
        logger.info("Model setup completed successfully!")
        check_model_availability()
    else:
        logger.error("Model setup failed!")
        return False
    
    return True


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Download models for animated avatar project")
    parser.add_argument("--check", action="store_true", help="Check model availability")
    parser.add_argument("--force", action="store_true", help="Force re-download existing models")
    
    args = parser.parse_args()
    
    if args.check:
        check_model_availability()
    else:
        if args.force:
            # Remove existing models to force re-download
            models_dir = Path("models/checkpoints")
            for model_info in MODELS.values():
                filepath = models_dir / model_info["filename"]
                if filepath.exists():
                    filepath.unlink()
                    logger.info(f"Removed existing {model_info['filename']}")
        
        setup_models()
'''

with open("animated-avatar-project/scripts/download_models.py", "w") as f:
    f.write(download_models_content.strip())

print("Created scripts/download_models.py")
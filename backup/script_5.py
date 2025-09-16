# Create src/utils/__init__.py
utils_init_content = '''
"""
Utility functions for the animated avatar project.
"""

from .helpers import *
from .image_utils import *
from .video_utils import *
'''

with open("animated-avatar-project/src/utils/__init__.py", "w") as f:
    f.write(utils_init_content.strip())

# Create src/utils/helpers.py
helpers_content = '''
"""
General utility functions for the animated avatar project.
"""

import os
import hashlib
import uuid
from pathlib import Path
from typing import Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def generate_unique_id() -> str:
    """Generate a unique identifier."""
    return str(uuid.uuid4())


def get_file_hash(file_path: Path) -> str:
    """Generate MD5 hash of a file."""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def ensure_dir_exists(directory: Path) -> None:
    """Ensure directory exists, create if it doesn\\'t."""
    directory.mkdir(parents=True, exist_ok=True)


def get_file_extension(filename: str) -> str:
    """Get file extension from filename."""
    return Path(filename).suffix.lower()


def is_valid_image(filename: str) -> bool:
    """Check if file has valid image extension."""
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
    return get_file_extension(filename) in valid_extensions


def is_valid_audio(filename: str) -> bool:
    """Check if file has valid audio extension."""
    valid_extensions = {'.wav', '.mp3', '.m4a', '.flac', '.aac'}
    return get_file_extension(filename) in valid_extensions


def is_valid_video(filename: str) -> bool:
    """Check if file has valid video extension."""
    valid_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm'}
    return get_file_extension(filename) in valid_extensions


def create_timestamp_filename(original_filename: str, prefix: str = "") -> str:
    """Create timestamped filename."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    extension = get_file_extension(original_filename)
    base_name = Path(original_filename).stem
    
    if prefix:
        return f"{prefix}_{timestamp}_{base_name}{extension}"
    return f"{timestamp}_{base_name}{extension}"


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system operations."""
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    
    return filename


class TaskResult:
    """Container for task results with metadata."""
    
    def __init__(self, success: bool, data: Any = None, error: str = None, 
                 metadata: Dict = None):
        self.success = success
        self.data = data
        self.error = error
        self.metadata = metadata or {}
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'success': self.success,
            'data': self.data,
            'error': self.error,
            'metadata': self.metadata,
            'timestamp': self.timestamp.isoformat()
        }


def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None) -> None:
    """Set up logging configuration."""
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Set up root logger
    logger = logging.getLogger()
    logger.setLevel(level)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler if specified
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
'''

with open("animated-avatar-project/src/utils/helpers.py", "w") as f:
    f.write(helpers_content.strip())

print("Created src/utils/__init__.py and src/utils/helpers.py")
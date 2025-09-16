# Create tests/test_avatar_generation.py
test_avatar_content = '''
"""
Tests for avatar generation functionality.
"""

import pytest
import numpy as np
from pathlib import Path
import tempfile
import shutil
from unittest.mock import Mock, patch

from src.avatar_generation.generate_avatar import StableDiffusionAvatarGenerator
from src.preprocessing.image_preprocessor import ImagePreprocessor
from src.utils.image_utils import load_image, save_image


class TestAvatarGeneration:
    """Test cases for avatar generation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.generator = StableDiffusionAvatarGenerator()
        self.preprocessor = ImagePreprocessor()
    
    def teardown_method(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def create_test_image(self, size=(512, 512)) -> np.ndarray:
        """Create a test image."""
        return np.random.randint(0, 255, (*size, 3), dtype=np.uint8)
    
    def test_avatar_generator_initialization(self):
        """Test avatar generator initialization."""
        generator = StableDiffusionAvatarGenerator()
        assert generator.device is not None
        assert generator.style_prompts is not None
        assert "realistic" in generator.style_prompts
    
    def test_get_available_styles(self):
        """Test getting available avatar styles."""
        styles = self.generator.get_available_styles()
        assert isinstance(styles, list)
        assert len(styles) > 0
        assert "realistic" in styles
        assert "artistic" in styles
    
    def test_add_custom_style(self):
        """Test adding custom avatar style."""
        custom_style = "test_style"
        custom_prompt = "test prompt for custom style"
        
        self.generator.add_custom_style(custom_style, custom_prompt)
        
        assert custom_style in self.generator.style_prompts
        assert self.generator.style_prompts[custom_style] == custom_prompt
    
    @patch('src.avatar_generation.generate_avatar.StableDiffusionImg2ImgPipeline')
    def test_generate_avatar_mock(self, mock_pipeline):
        """Test avatar generation with mocked pipeline."""
        # Mock the pipeline
        mock_pipeline_instance = Mock()
        mock_result = Mock()
        mock_result.images = [Mock()]
        mock_pipeline_instance.return_value = mock_result
        
        # Create test image
        test_image = self.create_test_image()
        
        # Mock the pipeline loading
        with patch.object(self.generator, 'load_models') as mock_load:
            mock_load.return_value.success = True
            self.generator.img2img_pipeline = mock_pipeline_instance
            
            result = self.generator.generate_avatar(
                input_image=test_image,
                style="realistic"
            )
        
        # The result should be a TaskResult with success=True if mocked properly
        assert hasattr(result, 'success')
    
    def test_preprocessing_integration(self):
        """Test integration with preprocessing."""
        test_image = self.create_test_image()
        
        # Test preprocessing
        result = self.preprocessor.preprocess_for_avatar_generation(test_image)
        
        assert result.success is True
        assert 'normalized' in result.data
        assert 'denormalized' in result.data
        assert result.metadata is not None
    
    def test_batch_avatar_generation_structure(self):
        """Test batch avatar generation structure."""
        from src.avatar_generation.generate_avatar import BatchAvatarGenerator
        
        batch_generator = BatchAvatarGenerator(self.generator)
        assert batch_generator.generator is not None
    
    def test_image_validation(self):
        """Test image validation utilities."""
        from src.utils.helpers import is_valid_image, is_valid_audio
        
        # Test image validation
        assert is_valid_image("test.jpg") is True
        assert is_valid_image("test.png") is True
        assert is_valid_image("test.txt") is False
        
        # Test audio validation
        assert is_valid_audio("test.wav") is True
        assert is_valid_audio("test.mp3") is True
        assert is_valid_audio("test.txt") is False
    
    def test_file_operations(self):
        """Test file operations."""
        test_image = self.create_test_image()
        test_file = self.temp_dir / "test_image.png"
        
        # Save image
        save_image(test_image, str(test_file))
        assert test_file.exists()
        
        # Load image
        loaded_image = load_image(str(test_file))
        assert loaded_image.shape == test_image.shape
    
    def test_config_validation(self):
        """Test configuration validation."""
        from src.config import settings
        
        assert settings.api_host is not None
        assert settings.api_port > 0
        assert settings.upload_dir is not None
        assert settings.output_dir is not None
'''

with open("animated-avatar-project/tests/test_avatar_generation.py", "w") as f:
    f.write(test_avatar_content.strip())

# Create tests/test_animation.py
test_animation_content = '''
"""
Tests for animation functionality.
"""

import pytest
import numpy as np
from pathlib import Path
import tempfile
import shutil
from unittest.mock import Mock, patch

from src.animation.avatar_animator import AvatarAnimator
from src.animation.expression_animator import ExpressionAnimator, Expression
from src.animation.lip_sync import LipSyncProcessor


class TestAnimation:
    """Test cases for animation functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.animator = AvatarAnimator()
        self.expression_animator = ExpressionAnimator()
        self.lip_sync_processor = LipSyncProcessor()
    
    def teardown_method(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def create_test_image(self, size=(512, 512)) -> np.ndarray:
        """Create a test image."""
        return np.random.randint(0, 255, (*size, 3), dtype=np.uint8)
    
    def create_test_audio_file(self) -> Path:
        """Create a test audio file."""
        audio_file = self.temp_dir / "test_audio.wav"
        # Create a dummy audio file (in practice, you'd create actual audio)
        audio_file.write_bytes(b"fake_audio_data")
        return audio_file
    
    def test_expression_enum(self):
        """Test expression enumeration."""
        assert Expression.HAPPY.value == "happy"
        assert Expression.SAD.value == "sad"
        assert Expression.NEUTRAL.value == "neutral"
    
    def test_expression_animator_initialization(self):
        """Test expression animator initialization."""
        animator = ExpressionAnimator()
        assert animator.expression_templates is not None
        assert Expression.HAPPY in animator.expression_templates
        assert Expression.SAD in animator.expression_templates
    
    def test_available_expressions(self):
        """Test getting available expressions."""
        from src.animation.expression_animator import FacialExpressionController
        
        controller = FacialExpressionController()
        expressions = controller.get_available_expressions()
        
        assert isinstance(expressions, list)
        assert len(expressions) > 0
        assert "happy" in expressions
        assert "neutral" in expressions
    
    def test_expression_preview(self):
        """Test expression preview functionality."""
        from src.animation.expression_animator import FacialExpressionController
        
        controller = FacialExpressionController()
        test_image = self.create_test_image()
        
        result = controller.preview_expression(
            test_image, 
            Expression.HAPPY, 
            strength=0.5
        )
        
        assert result.success is True
        assert result.data is not None
        assert result.metadata['expression'] == "happy"
        assert result.metadata['strength'] == 0.5
    
    def test_lip_sync_processor_initialization(self):
        """Test lip sync processor initialization."""
        processor = LipSyncProcessor()
        assert processor.wav2lip_animator is not None
        assert processor.available_backends is not None
        assert 'wav2lip' in processor.available_backends
    
    def test_create_silent_video(self):
        """Test creating silent video."""
        test_image = self.create_test_image()
        
        result = self.lip_sync_processor.create_silent_video(
            avatar_image=test_image,
            duration=2.0,
            expression='neutral'
        )
        
        assert result.success is True
        assert result.data is not None  # Should contain frames
        assert len(result.data) > 0
        assert result.metadata['animation_type'] == 'silent_video'
    
    def test_animation_options(self):
        """Test getting animation options."""
        options = self.animator.get_animation_options()
        
        assert isinstance(options, dict)
        assert 'expression_styles' in options
        assert 'gif_animations' in options
        assert 'lip_sync_backends' in options
        
        # Check specific options
        assert 'natural' in options['expression_styles']
        assert 'idle' in options['gif_animations']
    
    @patch('librosa.load')
    def test_custom_lip_sync_mock(self, mock_librosa):
        """Test custom lip sync with mocked audio."""
        # Mock audio data
        mock_librosa.return_value = (np.random.randn(16000), 16000)  # 1 second of audio
        
        test_image = self.create_test_image()
        audio_file = self.create_test_audio_file()
        
        result = self.lip_sync_processor._custom_lip_sync(
            avatar_image=test_image,
            audio_file=str(audio_file)
        )
        
        assert result.success is True
        assert result.data is not None
        assert result.metadata['animation_type'] == 'custom_lip_sync'
    
    def test_gif_creation_methods(self):
        """Test GIF creation methods."""
        test_image = self.create_test_image()
        
        # Test idle animation
        idle_frames = self.animator._create_idle_animation(test_image, 2.0, 15)
        assert len(idle_frames) > 0
        assert all(frame.shape == test_image.shape for frame in idle_frames)
        
        # Test blink animation
        blink_frames = self.animator._create_blink_animation(test_image, 3.0, 15)
        assert len(blink_frames) > 0
        
        # Test nod animation
        nod_frames = self.animator._create_nod_animation(test_image, 2.0, 15)
        assert len(nod_frames) > 0
    
    def test_frame_blending(self):
        """Test frame blending functionality."""
        test_image1 = self.create_test_image()
        test_image2 = self.create_test_image()
        
        blended = self.animator._blend_lip_sync_with_expression(test_image1, test_image2)
        
        assert blended.shape == test_image1.shape
        assert blended.dtype == np.uint8
        assert np.all(blended >= 0) and np.all(blended <= 255)
    
    def test_expression_timeline_generation(self):
        """Test expression timeline generation."""
        test_image = self.create_test_image()
        
        # Test natural style
        result = self.animator._generate_expression_timeline(
            test_image, duration=3.0, style='natural'
        )
        assert result.success is True
        
        # Test enthusiastic style
        result = self.animator._generate_expression_timeline(
            test_image, duration=3.0, style='enthusiastic'
        )
        assert result.success is True
    
    def test_video_utils_integration(self):
        """Test integration with video utilities."""
        from src.utils.video_utils import get_video_info
        
        # This would test actual video file operations
        # For now, just test that the functions are importable
        assert get_video_info is not None
'''

with open("animated-avatar-project/tests/test_animation.py", "w") as f:
    f.write(test_animation_content.strip())

# Create Dockerfile
dockerfile_content = '''
# Animated Avatar Project Dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    git \\
    wget \\
    curl \\
    ffmpeg \\
    libsm6 \\
    libxext6 \\
    libxrender-dev \\
    libglib2.0-0 \\
    libgl1-mesa-glx \\
    libgthread-2.0-0 \\
    libgtk-3-0 \\
    libavcodec-dev \\
    libavformat-dev \\
    libswscale-dev \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Install the project in development mode
RUN pip install -e .

# Create necessary directories
RUN mkdir -p data/raw/uploaded_images data/processed data/generated_avatars \\
             models/checkpoints models/trained logs

# Download models (optional - can be done at runtime)
# RUN python scripts/download_models.py

# Expose port
EXPOSE 8000

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8000/health || exit 1

# Default command
CMD ["python", "-m", "uvicorn", "src.webapp.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
'''

with open("animated-avatar-project/Dockerfile", "w") as f:
    f.write(dockerfile_content.strip())

print("Created tests/test_avatar_generation.py, tests/test_animation.py, and Dockerfile")
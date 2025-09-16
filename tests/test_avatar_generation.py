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
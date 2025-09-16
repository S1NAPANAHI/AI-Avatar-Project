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
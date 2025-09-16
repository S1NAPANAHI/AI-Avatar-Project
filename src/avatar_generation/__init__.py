"""
Avatar generation module using Stable Diffusion and other generative models.
"""

from .generate_avatar import AvatarGenerator, StableDiffusionAvatarGenerator
from .style_transfer import StyleTransfer
from .model_manager import ModelManager

__all__ = ['AvatarGenerator', 'StableDiffusionAvatarGenerator', 'StyleTransfer', 'ModelManager']
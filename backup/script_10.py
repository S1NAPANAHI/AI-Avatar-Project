# Create src/avatar_generation/__init__.py
avatar_gen_init_content = '''
"""
Avatar generation module using Stable Diffusion and other generative models.
"""

from .generate_avatar import AvatarGenerator, StableDiffusionAvatarGenerator
from .style_transfer import StyleTransfer
from .model_manager import ModelManager

__all__ = ['AvatarGenerator', 'StableDiffusionAvatarGenerator', 'StyleTransfer', 'ModelManager']
'''

with open("animated-avatar-project/src/avatar_generation/__init__.py", "w") as f:
    f.write(avatar_gen_init_content.strip())

# Create src/avatar_generation/generate_avatar.py
generate_avatar_content = '''
"""
Avatar generation using Stable Diffusion and other generative models.
"""

import torch
import numpy as np
from typing import Dict, List, Optional, Any, Union
import logging
from pathlib import Path
from PIL import Image
import gc

from diffusers import (
    StableDiffusionPipeline, 
    StableDiffusionImg2ImgPipeline,
    DiffusionPipeline,
    DPMSolverMultistepScheduler
)
from transformers import CLIPTextModel, CLIPTokenizer

from ..utils.helpers import TaskResult, generate_unique_id
from ..utils.image_utils import normalize_image, denormalize_image
from ..config import settings

logger = logging.getLogger(__name__)


class AvatarGenerator:
    """Base class for avatar generation."""
    
    def __init__(self):
        self.device = torch.device("cuda" if settings.use_gpu and torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
    
    def generate_avatar(self, input_image: np.ndarray, 
                       style: str = "realistic",
                       **kwargs) -> TaskResult:
        """Generate avatar from input image."""
        raise NotImplementedError("Subclasses must implement generate_avatar method")
    
    def cleanup_memory(self):
        """Clean up GPU memory."""
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        gc.collect()


class StableDiffusionAvatarGenerator(AvatarGenerator):
    """Avatar generation using Stable Diffusion."""
    
    def __init__(self, model_id: str = None, lora_path: str = None):
        super().__init__()
        
        self.model_id = model_id or settings.stable_diffusion_model
        self.lora_path = lora_path or settings.lora_model_path
        
        self.txt2img_pipeline = None
        self.img2img_pipeline = None
        
        # Avatar styles and their prompts
        self.style_prompts = {
            "realistic": "high quality portrait, realistic, detailed face, professional lighting",
            "artistic": "artistic portrait, painterly style, beautiful colors, expressive",
            "cartoon": "cartoon style, animated character, colorful, friendly expression",
            "anime": "anime style, manga character, large eyes, detailed hair",
            "cyberpunk": "cyberpunk style, futuristic, neon colors, digital art",
            "vintage": "vintage portrait, classic style, sepia tones, timeless",
            "minimalist": "minimalist portrait, clean lines, simple colors, modern"
        }
        
        self.negative_prompt = "blurry, low quality, distorted, deformed, ugly, bad anatomy, extra limbs"
    
    def load_models(self) -> TaskResult:
        """Load Stable Diffusion models."""
        try:
            logger.info(f"Loading Stable Diffusion model: {self.model_id}")
            
            # Load text-to-image pipeline
            self.txt2img_pipeline = StableDiffusionPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.float16 if self.device.type == "cuda" else torch.float32,
                safety_checker=None,
                requires_safety_checker=False
            )
            
            # Load image-to-image pipeline
            self.img2img_pipeline = StableDiffusionImg2ImgPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.float16 if self.device.type == "cuda" else torch.float32,
                safety_checker=None,
                requires_safety_checker=False
            )
            
            # Use DPM solver for faster generation
            scheduler = DPMSolverMultistepScheduler.from_config(
                self.txt2img_pipeline.scheduler.config
            )
            self.txt2img_pipeline.scheduler = scheduler
            self.img2img_pipeline.scheduler = scheduler
            
            # Move to device
            self.txt2img_pipeline.to(self.device)
            self.img2img_pipeline.to(self.device)
            
            # Enable memory efficient attention
            if hasattr(self.txt2img_pipeline, "enable_attention_slicing"):
                self.txt2img_pipeline.enable_attention_slicing()
                self.img2img_pipeline.enable_attention_slicing()
            
            # Load LoRA if available
            if self.lora_path and Path(self.lora_path).exists():
                self._load_lora_weights()
            
            logger.info("Stable Diffusion models loaded successfully")
            return TaskResult(success=True, data="Models loaded")
            
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            return TaskResult(success=False, error=str(e))
    
    def _load_lora_weights(self):
        """Load LoRA weights for fine-tuned avatar generation."""
        try:
            logger.info(f"Loading LoRA weights from: {self.lora_path}")
            # Implementation depends on LoRA format and diffusers version
            # This is a placeholder for LoRA loading logic
            pass
        except Exception as e:
            logger.warning(f"Could not load LoRA weights: {str(e)}")
    
    def generate_avatar(self, input_image: np.ndarray, 
                       style: str = "realistic",
                       strength: float = 0.8,
                       guidance_scale: float = 7.5,
                       num_inference_steps: int = 20,
                       custom_prompt: str = None,
                       **kwargs) -> TaskResult:
        """
        Generate avatar using image-to-image translation.
        
        Args:
            input_image: Input face image (RGB, normalized or not)
            style: Avatar style from predefined styles
            strength: How much to transform the input image (0-1)
            guidance_scale: How closely to follow the prompt (1-20)
            num_inference_steps: Number of denoising steps
            custom_prompt: Custom prompt instead of style-based prompt
        """
        try:
            if self.img2img_pipeline is None:
                load_result = self.load_models()
                if not load_result.success:
                    return load_result
            
            # Prepare input image
            if input_image.dtype == np.float32 and input_image.max() <= 1.0:
                # Denormalize if normalized
                input_image = denormalize_image(input_image)
            
            pil_image = Image.fromarray(input_image.astype(np.uint8))
            pil_image = pil_image.resize(settings.avatar_output_size)
            
            # Prepare prompt
            if custom_prompt:
                prompt = custom_prompt
            else:
                base_prompt = self.style_prompts.get(style, self.style_prompts["realistic"])
                prompt = f"portrait of a person, {base_prompt}"
            
            logger.info(f"Generating {style} avatar with prompt: {prompt}")
            
            # Generate avatar
            with torch.autocast(self.device.type):
                result = self.img2img_pipeline(
                    prompt=prompt,
                    image=pil_image,
                    strength=strength,
                    guidance_scale=guidance_scale,
                    num_inference_steps=num_inference_steps,
                    negative_prompt=self.negative_prompt,
                    generator=torch.Generator(device=self.device).manual_seed(kwargs.get('seed', 42))
                ).images[0]
            
            # Convert back to numpy array
            avatar_array = np.array(result)
            
            metadata = {
                'style': style,
                'prompt': prompt,
                'strength': strength,
                'guidance_scale': guidance_scale,
                'num_inference_steps': num_inference_steps,
                'seed': kwargs.get('seed', 42),
                'model_id': self.model_id,
                'avatar_id': generate_unique_id()
            }
            
            self.cleanup_memory()
            
            return TaskResult(
                success=True,
                data=avatar_array,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error generating avatar: {str(e)}")
            self.cleanup_memory()
            return TaskResult(success=False, error=str(e))
    
    def generate_text_to_avatar(self, prompt: str,
                               width: int = None,
                               height: int = None,
                               guidance_scale: float = 7.5,
                               num_inference_steps: int = 20,
                               **kwargs) -> TaskResult:
        """Generate avatar from text prompt only."""
        try:
            if self.txt2img_pipeline is None:
                load_result = self.load_models()
                if not load_result.success:
                    return load_result
            
            width = width or settings.avatar_output_size[0]
            height = height or settings.avatar_output_size[1]
            
            logger.info(f"Generating avatar from text: {prompt}")
            
            with torch.autocast(self.device.type):
                result = self.txt2img_pipeline(
                    prompt=prompt,
                    width=width,
                    height=height,
                    guidance_scale=guidance_scale,
                    num_inference_steps=num_inference_steps,
                    negative_prompt=self.negative_prompt,
                    generator=torch.Generator(device=self.device).manual_seed(kwargs.get('seed', 42))
                ).images[0]
            
            avatar_array = np.array(result)
            
            metadata = {
                'generation_type': 'text_to_image',
                'prompt': prompt,
                'guidance_scale': guidance_scale,
                'num_inference_steps': num_inference_steps,
                'size': (width, height),
                'seed': kwargs.get('seed', 42),
                'avatar_id': generate_unique_id()
            }
            
            self.cleanup_memory()
            
            return TaskResult(
                success=True,
                data=avatar_array,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error generating text-to-avatar: {str(e)}")
            self.cleanup_memory()
            return TaskResult(success=False, error=str(e))
    
    def generate_variations(self, base_image: np.ndarray,
                           num_variations: int = 4,
                           variation_strength: float = 0.6) -> List[TaskResult]:
        """Generate multiple variations of a base avatar."""
        variations = []
        
        for i in range(num_variations):
            seed = np.random.randint(0, 2**32 - 1)
            
            result = self.generate_avatar(
                input_image=base_image,
                strength=variation_strength,
                seed=seed
            )
            
            if result.success:
                result.metadata['variation_index'] = i
                result.metadata['base_avatar'] = True
            
            variations.append(result)
        
        return variations
    
    def get_available_styles(self) -> List[str]:
        """Get list of available avatar styles."""
        return list(self.style_prompts.keys())
    
    def add_custom_style(self, style_name: str, prompt: str):
        """Add a custom style prompt."""
        self.style_prompts[style_name] = prompt
        logger.info(f"Added custom style '{style_name}': {prompt}")


class BatchAvatarGenerator:
    """Generate avatars in batches for efficiency."""
    
    def __init__(self, generator: AvatarGenerator):
        self.generator = generator
    
    def generate_batch(self, images: List[np.ndarray],
                      style: str = "realistic",
                      batch_config: Dict[str, Any] = None) -> List[TaskResult]:
        """Generate avatars for a batch of images."""
        config = batch_config or {}
        results = []
        
        for i, image in enumerate(images):
            logger.info(f"Processing image {i+1}/{len(images)}")
            
            # Use batch-specific config if provided
            image_config = config.get(f'image_{i}', {})
            merged_config = {**config, **image_config}
            
            result = self.generator.generate_avatar(
                input_image=image,
                style=style,
                **merged_config
            )
            
            result.metadata['batch_index'] = i
            results.append(result)
        
        return results
    
    def generate_style_comparison(self, image: np.ndarray,
                                 styles: List[str] = None) -> Dict[str, TaskResult]:
        """Generate the same avatar in different styles for comparison."""
        styles = styles or self.generator.get_available_styles()
        
        comparison_results = {}
        for style in styles:
            result = self.generator.generate_avatar(
                input_image=image,
                style=style,
                seed=42  # Same seed for consistency
            )
            comparison_results[style] = result
        
        return comparison_results
'''

with open("animated-avatar-project/src/avatar_generation/generate_avatar.py", "w") as f:
    f.write(generate_avatar_content.strip())

print("Created src/avatar_generation/__init__.py and src/avatar_generation/generate_avatar.py")
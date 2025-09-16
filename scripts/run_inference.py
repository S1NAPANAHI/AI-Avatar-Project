"""
Script to run batch inference for the animated avatar project.
"""

import argparse
import logging
from pathlib import Path
import json
from typing import List, Dict, Any
import asyncio

from src.avatar_generation.generate_avatar import StableDiffusionAvatarGenerator
from src.animation.avatar_animator import AvatarAnimator
from src.preprocessing.image_preprocessor import ImagePreprocessor
from src.utils.image_utils import load_image, save_image
from src.utils.video_utils import save_video
from src.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BatchProcessor:
    """Batch processing for avatar generation and animation."""
    
    def __init__(self):
        self.generator = StableDiffusionAvatarGenerator()
        self.animator = AvatarAnimator()
        self.preprocessor = ImagePreprocessor()
    
    def initialize(self):
        """Initialize models."""
        logger.info("Initializing models...")
        
        # Load avatar generator
        load_result = self.generator.load_models()
        if not load_result.success:
            logger.error(f"Failed to load avatar generator: {load_result.error}")
            return False
        
        logger.info("Models initialized successfully")
        return True
    
    def batch_generate_avatars(self, 
                              image_dir: Path, 
                              output_dir: Path,
                              style: str = "realistic",
                              config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate avatars for all images in directory."""
        config = config or {}
        
        # Get all image files
        image_files = []
        for ext in ["*.jpg", "*.jpeg", "*.png", "*.bmp"]:
            image_files.extend(image_dir.glob(ext))
        
        if not image_files:
            logger.error(f"No image files found in {image_dir}")
            return {"success": False, "error": "No images found"}
        
        logger.info(f"Processing {len(image_files)} images...")
        
        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = []
        successful = 0
        failed = 0
        
        for i, image_file in enumerate(image_files):
            logger.info(f"Processing {i+1}/{len(image_files)}: {image_file.name}")
            
            try:
                # Load image
                image = load_image(str(image_file))
                
                # Preprocess if enabled
                if config.get("preprocess", True):
                    preprocess_result = self.preprocessor.preprocess_for_avatar_generation(image)
                    if preprocess_result.success:
                        processed_image = preprocess_result.data["denormalized"]
                    else:
                        logger.warning(f"Preprocessing failed for {image_file.name}, using original")
                        processed_image = image
                else:
                    processed_image = image
                
                # Generate avatar
                generation_result = self.generator.generate_avatar(
                    input_image=processed_image,
                    style=style,
                    **{k: v for k, v in config.items() if k not in ["preprocess"]}
                )
                
                if generation_result.success:
                    # Save avatar
                    output_filename = f"{image_file.stem}_avatar_{style}.png"
                    output_path = output_dir / output_filename
                    save_image(generation_result.data, str(output_path))
                    
                    results.append({
                        "input_file": str(image_file),
                        "output_file": str(output_path),
                        "success": True,
                        "metadata": generation_result.metadata
                    })
                    successful += 1
                    
                    logger.info(f"✓ Generated avatar: {output_filename}")
                    
                else:
                    results.append({
                        "input_file": str(image_file),
                        "success": False,
                        "error": generation_result.error
                    })
                    failed += 1
                    
                    logger.error(f"✗ Failed to generate avatar: {generation_result.error}")
                
            except Exception as e:
                results.append({
                    "input_file": str(image_file),
                    "success": False,
                    "error": str(e)
                })
                failed += 1
                
                logger.error(f"✗ Error processing {image_file.name}: {str(e)}")
        
        # Save results summary
        summary = {
            "total_processed": len(image_files),
            "successful": successful,
            "failed": failed,
            "success_rate": successful / len(image_files) if image_files else 0,
            "results": results
        }
        
        summary_file = output_dir / "batch_results.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Batch processing completed:")
        logger.info(f"  Total: {len(image_files)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Failed: {failed}")
        logger.info(f"  Success rate: {summary['success_rate']:.2%}")
        logger.info(f"  Results saved to: {summary_file}")
        
        return summary
    
    def batch_animate_avatars(self,
                             avatar_dir: Path,
                             audio_dir: Path,
                             output_dir: Path,
                             config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create animated talking avatars from avatar images and audio files."""
        config = config or {}
        
        # Get avatar files
        avatar_files = []
        for ext in ["*.jpg", "*.jpeg", "*.png"]:
            avatar_files.extend(avatar_dir.glob(ext))
        
        # Get audio files
        audio_files = []
        for ext in ["*.wav", "*.mp3", "*.m4a"]:
            audio_files.extend(audio_dir.glob(ext))
        
        if not avatar_files:
            logger.error(f"No avatar files found in {avatar_dir}")
            return {"success": False, "error": "No avatars found"}
        
        if not audio_files:
            logger.error(f"No audio files found in {audio_dir}")
            return {"success": False, "error": "No audio files found"}
        
        logger.info(f"Creating animations for {len(avatar_files)} avatars with {len(audio_files)} audio files")
        
        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = []
        successful = 0
        failed = 0
        
        # Process each combination or match by name
        for i, avatar_file in enumerate(avatar_files):
            # Try to find matching audio file
            audio_file = None
            for af in audio_files:
                if af.stem == avatar_file.stem:
                    audio_file = af
                    break
            
            if not audio_file:
                # Use first audio file as default
                audio_file = audio_files[0]
            
            logger.info(f"Processing {i+1}/{len(avatar_files)}: {avatar_file.name} + {audio_file.name}")
            
            try:
                # Load avatar image
                avatar_image = load_image(str(avatar_file))
                
                # Create talking avatar
                animation_result = self.animator.create_talking_avatar(
                    avatar_image=avatar_image,
                    audio_file=str(audio_file),
                    expression_style=config.get("expression_style", "natural"),
                    include_expressions=config.get("include_expressions", True)
                )
                
                if animation_result.success:
                    # Save animated video
                    output_filename = f"{avatar_file.stem}_talking.mp4"
                    output_path = output_dir / output_filename
                    
                    save_video(
                        animation_result.data, 
                        str(output_path), 
                        fps=settings.video_fps
                    )
                    
                    results.append({
                        "avatar_file": str(avatar_file),
                        "audio_file": str(audio_file),
                        "output_file": str(output_path),
                        "success": True,
                        "metadata": animation_result.metadata
                    })
                    successful += 1
                    
                    logger.info(f"✓ Created animation: {output_filename}")
                    
                else:
                    results.append({
                        "avatar_file": str(avatar_file),
                        "audio_file": str(audio_file),
                        "success": False,
                        "error": animation_result.error
                    })
                    failed += 1
                    
                    logger.error(f"✗ Failed to create animation: {animation_result.error}")
                
            except Exception as e:
                results.append({
                    "avatar_file": str(avatar_file),
                    "audio_file": str(audio_file),
                    "success": False,
                    "error": str(e)
                })
                failed += 1
                
                logger.error(f"✗ Error processing {avatar_file.name}: {str(e)}")
        
        # Save results summary
        summary = {
            "total_processed": len(avatar_files),
            "successful": successful,
            "failed": failed,
            "success_rate": successful / len(avatar_files) if avatar_files else 0,
            "results": results
        }
        
        summary_file = output_dir / "animation_results.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Animation batch processing completed:")
        logger.info(f"  Total: {len(avatar_files)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Failed: {failed}")
        logger.info(f"  Success rate: {summary['success_rate']:.2%}")
        logger.info(f"  Results saved to: {summary_file}")
        
        return summary


def load_config(config_file: Path) -> Dict[str, Any]:
    """Load configuration from JSON file."""
    if config_file.exists():
        with open(config_file, 'r') as f:
            return json.load(f)
    return {}


def main():
    parser = argparse.ArgumentParser(description="Run batch inference for animated avatars")
    parser.add_argument("--mode", choices=["generate", "animate", "both"], 
                       required=True, help="Processing mode")
    parser.add_argument("--input-dir", type=Path, required=True, 
                       help="Input directory with images")
    parser.add_argument("--output-dir", type=Path, required=True, 
                       help="Output directory for results")
    parser.add_argument("--audio-dir", type=Path, 
                       help="Directory with audio files (for animation mode)")
    parser.add_argument("--style", default="realistic", 
                       help="Avatar style")
    parser.add_argument("--config", type=Path, 
                       help="Configuration file (JSON)")
    parser.add_argument("--expression-style", default="natural",
                       help="Expression style for animations")
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config) if args.config else {}
    
    # Override config with command line arguments
    if args.style:
        config["style"] = args.style
    if args.expression_style:
        config["expression_style"] = args.expression_style
    
    # Initialize processor
    processor = BatchProcessor()
    if not processor.initialize():
        logger.error("Failed to initialize models")
        return
    
    # Create output directory
    args.output_dir.mkdir(parents=True, exist_ok=True)
    
    # Process based on mode
    if args.mode == "generate" or args.mode == "both":
        logger.info("Starting avatar generation...")
        
        generation_output = args.output_dir / "generated_avatars"
        result = processor.batch_generate_avatars(
            image_dir=args.input_dir,
            output_dir=generation_output,
            style=config.get("style", "realistic"),
            config=config
        )
        
        if not result.get("success", True):
            logger.error("Avatar generation failed")
            return
    
    if args.mode == "animate" or args.mode == "both":
        logger.info("Starting avatar animation...")
        
        if not args.audio_dir:
            logger.error("Audio directory is required for animation mode")
            return
        
        # Use generated avatars if in 'both' mode, otherwise use input directory
        if args.mode == "both":
            avatar_dir = args.output_dir / "generated_avatars"
        else:
            avatar_dir = args.input_dir
        
        animation_output = args.output_dir / "animated_avatars"
        result = processor.batch_animate_avatars(
            avatar_dir=avatar_dir,
            audio_dir=args.audio_dir,
            output_dir=animation_output,
            config=config
        )
        
        if not result.get("success", True):
            logger.error("Avatar animation failed")
            return
    
    logger.info("Batch processing completed successfully!")


if __name__ == "__main__":
    main()
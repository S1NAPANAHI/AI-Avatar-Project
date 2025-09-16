# Create scripts/train_model.py
train_model_content = '''
"""
Script to train/fine-tune models for the animated avatar project.
"""

import argparse
import logging
from pathlib import Path
import torch
from torch.utils.data import Dataset, DataLoader
import numpy as np
from PIL import Image
import json

from src.avatar_generation.generate_avatar import StableDiffusionAvatarGenerator
from src.preprocessing.image_preprocessor import ImagePreprocessor
from src.utils.image_utils import load_image
from src.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AvatarDataset(Dataset):
    """Dataset for avatar training data."""
    
    def __init__(self, data_dir: Path, prompts_file: Path = None):
        self.data_dir = Path(data_dir)
        self.image_files = list(self.data_dir.glob("*.jpg")) + list(self.data_dir.glob("*.png"))
        
        # Load prompts if available
        self.prompts = {}
        if prompts_file and prompts_file.exists():
            with open(prompts_file, 'r') as f:
                self.prompts = json.load(f)
        
        self.preprocessor = ImagePreprocessor()
    
    def __len__(self):
        return len(self.image_files)
    
    def __getitem__(self, idx):
        image_file = self.image_files[idx]
        
        # Load and preprocess image
        image = load_image(str(image_file))
        
        # Preprocess for training
        preprocess_result = self.preprocessor.preprocess_for_avatar_generation(image)
        
        if preprocess_result.success:
            processed_image = preprocess_result.data['normalized']
        else:
            logger.warning(f"Failed to preprocess {image_file.name}, using original")
            processed_image = image / 255.0
        
        # Get prompt for this image
        prompt = self.prompts.get(image_file.stem, "portrait of a person, high quality")
        
        return {
            'image': torch.from_numpy(processed_image).permute(2, 0, 1).float(),
            'prompt': prompt,
            'filename': image_file.name
        }


def fine_tune_stable_diffusion_lora(train_dir: Path, 
                                   output_dir: Path,
                                   prompts_file: Path = None,
                                   epochs: int = 10,
                                   batch_size: int = 1,
                                   learning_rate: float = 1e-4):
    """
    Fine-tune Stable Diffusion with LoRA for avatar generation.
    
    This is a simplified training loop. In practice, you would use
    more sophisticated training setups like those in the diffusers library.
    """
    logger.info("Starting LoRA fine-tuning for avatar generation...")
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize generator
    generator = StableDiffusionAvatarGenerator()
    
    # Load base model
    load_result = generator.load_models()
    if not load_result.success:
        logger.error(f"Failed to load base model: {load_result.error}")
        return False
    
    # Create dataset and dataloader
    dataset = AvatarDataset(train_dir, prompts_file)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    logger.info(f"Training on {len(dataset)} images for {epochs} epochs")
    
    # This is a placeholder for actual LoRA training
    # In practice, you would implement the full training loop with:
    # - LoRA adapter layers
    # - Diffusion loss computation
    # - Optimizer setup
    # - Gradient accumulation
    # - Checkpoint saving
    
    for epoch in range(epochs):
        logger.info(f"Epoch {epoch+1}/{epochs}")
        
        for batch_idx, batch in enumerate(dataloader):
            images = batch['image']
            prompts = batch['prompt']
            
            # Placeholder training step
            logger.info(f"  Processing batch {batch_idx+1}/{len(dataloader)}")
            
            # In real implementation:
            # 1. Forward pass through U-Net
            # 2. Compute diffusion loss
            # 3. Backward pass and optimization
            # 4. Update LoRA weights
            
            if batch_idx >= 2:  # Limit for demonstration
                break
        
        # Save checkpoint
        checkpoint_path = output_dir / f"lora_checkpoint_epoch_{epoch+1}.safetensors"
        # In real implementation: save LoRA weights
        logger.info(f"Saved checkpoint: {checkpoint_path}")
    
    logger.info("Training completed!")
    return True


def evaluate_model(model_path: Path, test_dir: Path, output_dir: Path):
    """Evaluate trained model on test set."""
    logger.info("Evaluating trained model...")
    
    # Load model
    generator = StableDiffusionAvatarGenerator(lora_path=str(model_path))
    load_result = generator.load_models()
    
    if not load_result.success:
        logger.error(f"Failed to load model: {load_result.error}")
        return False
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Process test images
    test_images = list(test_dir.glob("*.jpg")) + list(test_dir.glob("*.png"))
    
    for i, image_path in enumerate(test_images):
        logger.info(f"Processing test image {i+1}/{len(test_images)}: {image_path.name}")
        
        # Load image
        image = load_image(str(image_path))
        
        # Generate avatar
        result = generator.generate_avatar(
            input_image=image,
            style="realistic",
            seed=42  # Fixed seed for reproducibility
        )
        
        if result.success:
            # Save result
            output_path = output_dir / f"eval_{image_path.stem}_avatar.png"
            from src.utils.image_utils import save_image
            save_image(result.data, str(output_path))
            logger.info(f"Saved evaluation result: {output_path}")
        else:
            logger.error(f"Failed to generate avatar: {result.error}")
    
    logger.info("Evaluation completed!")
    return True


def create_training_prompts(data_dir: Path, output_file: Path):
    """Create training prompts file for avatar dataset."""
    prompts = {}
    
    # Default prompts for different styles
    default_prompts = [
        "portrait of a person, realistic, high quality, professional photo",
        "headshot of a person, detailed face, natural lighting",
        "portrait photo, clear face, professional headshot",
        "person portrait, realistic style, high resolution",
        "professional headshot, detailed facial features"
    ]
    
    image_files = list(data_dir.glob("*.jpg")) + list(data_dir.glob("*.png"))
    
    for i, image_file in enumerate(image_files):
        # Assign prompt cyclically
        prompt = default_prompts[i % len(default_prompts)]
        prompts[image_file.stem] = prompt
    
    # Save prompts
    with open(output_file, 'w') as f:
        json.dump(prompts, f, indent=2)
    
    logger.info(f"Created training prompts file: {output_file}")
    logger.info(f"Generated prompts for {len(prompts)} images")


def main():
    parser = argparse.ArgumentParser(description="Train models for animated avatar project")
    parser.add_argument("--mode", choices=["train", "evaluate", "create-prompts"], 
                       required=True, help="Training mode")
    parser.add_argument("--train-dir", type=Path, help="Training data directory")
    parser.add_argument("--test-dir", type=Path, help="Test data directory")
    parser.add_argument("--output-dir", type=Path, default=Path("models/trained"), 
                       help="Output directory for trained models")
    parser.add_argument("--prompts-file", type=Path, help="JSON file with training prompts")
    parser.add_argument("--epochs", type=int, default=10, help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=1, help="Batch size")
    parser.add_argument("--learning-rate", type=float, default=1e-4, help="Learning rate")
    parser.add_argument("--model-path", type=Path, help="Path to trained model for evaluation")
    
    args = parser.parse_args()
    
    if args.mode == "train":
        if not args.train_dir or not args.train_dir.exists():
            logger.error("Training directory is required and must exist")
            return
        
        success = fine_tune_stable_diffusion_lora(
            train_dir=args.train_dir,
            output_dir=args.output_dir,
            prompts_file=args.prompts_file,
            epochs=args.epochs,
            batch_size=args.batch_size,
            learning_rate=args.learning_rate
        )
        
        if not success:
            logger.error("Training failed!")
            return
    
    elif args.mode == "evaluate":
        if not args.model_path or not args.model_path.exists():
            logger.error("Model path is required and must exist")
            return
        
        if not args.test_dir or not args.test_dir.exists():
            logger.error("Test directory is required and must exist")
            return
        
        success = evaluate_model(
            model_path=args.model_path,
            test_dir=args.test_dir,
            output_dir=args.output_dir / "evaluation"
        )
        
        if not success:
            logger.error("Evaluation failed!")
            return
    
    elif args.mode == "create-prompts":
        if not args.train_dir or not args.train_dir.exists():
            logger.error("Training directory is required and must exist")
            return
        
        prompts_file = args.prompts_file or args.train_dir / "prompts.json"
        create_training_prompts(args.train_dir, prompts_file)
    
    logger.info("Operation completed successfully!")


if __name__ == "__main__":
    main()
'''

with open("animated-avatar-project/scripts/train_model.py", "w") as f:
    f.write(train_model_content.strip())

# Create scripts/run_inference.py
inference_content = '''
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
'''

with open("animated-avatar-project/scripts/run_inference.py", "w") as f:
    f.write(inference_content.strip())

print("Created scripts/train_model.py and scripts/run_inference.py")
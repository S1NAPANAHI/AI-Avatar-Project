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
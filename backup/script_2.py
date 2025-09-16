# Create setup.py
setup_content = '''
from setuptools import setup, find_packages

setup(
    name="animated-avatar-project",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered animated avatar generator from photos",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/animated-avatar-project",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=open("requirements.txt").read().splitlines(),
    entry_points={
        "console_scripts": [
            "avatar-gen=src.webapp.api.main:main",
        ],
    },
)
'''

with open("animated-avatar-project/setup.py", "w") as f:
    f.write(setup_content.strip())

# Create .env.example
env_content = '''
# API Configuration
API_HOST=localhost
API_PORT=8000
DEBUG=True

# Model Configuration
STABLE_DIFFUSION_MODEL=runwayml/stable-diffusion-v1-5
LORA_MODEL_PATH=./models/trained/avatar_lora.safetensors
WAV2LIP_MODEL_PATH=./models/checkpoints/wav2lip_gan.pth

# File Storage
UPLOAD_DIR=./data/raw/uploaded_images
OUTPUT_DIR=./data/generated_avatars
MAX_FILE_SIZE=10485760  # 10MB

# Redis Configuration (for async tasks)
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# GPU Configuration
USE_GPU=True
GPU_MEMORY_FRACTION=0.8

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log
'''

with open("animated-avatar-project/.env.example", "w") as f:
    f.write(env_content.strip())

print("Created setup.py and .env.example")
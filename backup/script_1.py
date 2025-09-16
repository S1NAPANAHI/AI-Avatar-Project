# Create requirements.txt
requirements_content = """
# Core ML and Computer Vision
torch>=2.0.0
torchvision>=0.15.0
opencv-python>=4.8.0
face-recognition>=1.3.0
mediapipe>=0.10.0
transformers>=4.30.0
diffusers>=0.20.0
accelerate>=0.20.0
xformers>=0.0.20

# Audio Processing
librosa>=0.10.0
soundfile>=0.12.0
pydub>=0.25.1

# Image Processing
Pillow>=9.5.0
imageio>=2.31.0
scikit-image>=0.21.0

# Web Framework
fastapi>=0.100.0
uvicorn>=0.23.0
python-multipart>=0.0.6
jinja2>=3.1.0
python-jose>=3.3.0
passlib>=1.7.4

# Data Science
numpy>=1.24.0
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0

# Utilities
python-dotenv>=1.0.0
pydantic>=2.0.0
requests>=2.31.0
tqdm>=4.65.0
click>=8.1.0

# Development and Testing
pytest>=7.4.0
black>=23.7.0
flake8>=6.0.0
pre-commit>=3.3.0

# Optional: For advanced features
gradio>=3.40.0
streamlit>=1.25.0
celery>=5.3.0
redis>=4.6.0
"""

with open("animated-avatar-project/requirements.txt", "w") as f:
    f.write(requirements_content.strip())

print("Created requirements.txt")
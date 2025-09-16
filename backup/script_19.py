# Create docs/architecture.md
architecture_content = '''
# Animated Avatar Project Architecture

## Overview

The Animated Avatar Project is a comprehensive AI-powered system for creating animated avatars from photos. The system combines state-of-the-art machine learning models with a modern web application to provide users with an intuitive interface for avatar generation and animation.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Upload    │  │  Generate   │  │   Animate   │        │
│  │ Interface   │  │  Interface  │  │ Interface   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   API Layer (FastAPI)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Upload    │  │  Avatar     │  │ Animation   │        │
│  │ Endpoints   │  │ Endpoints   │  │ Endpoints   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  Service Layer                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Avatar    │  │ Animation   │  │    File     │        │
│  │  Service    │  │  Service    │  │  Service    │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Core ML Pipeline                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │Preprocessing│  │   Avatar    │  │  Animation  │        │
│  │   Module    │  │ Generation  │  │   Module    │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Model Layer                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Stable    │  │   Wav2Lip   │  │   Face      │        │
│  │ Diffusion   │  │    Model    │  │ Detection   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Preprocessing Module

**Location**: `src/preprocessing/`

**Purpose**: Handles image preprocessing, face detection, and preparation for avatar generation.

**Key Components**:
- `FaceDetector`: Multi-method face detection (OpenCV, DNN, face_recognition)
- `FaceCropper`: Face cropping and alignment
- `ImagePreprocessor`: Complete preprocessing pipeline

**Data Flow**:
1. Raw image input
2. Face detection and validation
3. Face cropping with padding
4. Image enhancement and normalization
5. Output prepared for avatar generation

### 2. Avatar Generation Module

**Location**: `src/avatar_generation/`

**Purpose**: Generates stylized avatars from preprocessed images using AI models.

**Key Components**:
- `StableDiffusionAvatarGenerator`: Main avatar generation using Stable Diffusion
- `StyleTransfer`: Style transfer and artistic effects
- `ModelManager`: Model loading and management

**Supported Styles**:
- Realistic
- Artistic
- Cartoon
- Anime
- Cyberpunk
- Vintage
- Minimalist

### 3. Animation Module

**Location**: `src/animation/`

**Purpose**: Creates animated avatars with lip-sync and facial expressions.

**Key Components**:
- `Wav2LipAnimator`: Lip-sync animation using Wav2Lip
- `ExpressionAnimator`: Facial expression animation
- `AvatarAnimator`: Main animation coordinator

**Animation Types**:
- Talking avatars (with audio)
- Expression sequences
- Animated GIFs (idle, blink, nod)
- Silent videos with expressions

### 4. Web Application

**Location**: `src/webapp/`

**Purpose**: User interface and API for the avatar system.

**Components**:
- **API** (`src/webapp/api/`): FastAPI backend with REST endpoints
- **Frontend** (`src/webapp/frontend/`): React application

**Key Features**:
- File upload and validation
- Real-time processing status
- Avatar style selection
- Animation configuration
- Download management

## Data Pipeline

### Avatar Generation Pipeline

```
Raw Image → Face Detection → Face Cropping → Image Enhancement 
    ↓
Stable Diffusion → Style Transfer → Avatar Output → Save/Return
```

### Animation Pipeline

```
Avatar Image + Audio → Preprocessing → Lip-Sync Generation 
    ↓
Expression Animation → Frame Blending → Video Encoding → Output
```

## Model Integration

### Stable Diffusion Integration

- **Base Model**: configurable (default: runwayml/stable-diffusion-v1-5)
- **LoRA Support**: Fine-tuning for avatar-specific generation
- **Optimizations**: Memory management, attention slicing
- **Schedulers**: DPM solver for faster generation

### Wav2Lip Integration

- **Model**: Pre-trained Wav2Lip GAN
- **Input**: Avatar image + audio file
- **Output**: Lip-synced video frames
- **Preprocessing**: Audio feature extraction (mel spectrograms)

### Face Detection

- **Multi-method**: OpenCV Haar cascades, DNN, face_recognition library
- **Fallback System**: Automatic method selection and fallback
- **Confidence Filtering**: Configurable confidence thresholds

## Performance Considerations

### GPU Optimization

- Automatic GPU/CPU selection
- Memory management with cleanup
- Batch processing support
- Model offloading for memory efficiency

### Caching Strategy

- Model loading cache
- Preprocessed image cache
- Generated avatar cache
- Configurable cache expiration

### Scalability

- Async processing for non-blocking operations
- Background task queue for long-running jobs
- Batch processing endpoints
- Resource cleanup automation

## Configuration Management

### Environment Variables

```env
# Core Configuration
API_HOST=localhost
API_PORT=8000
DEBUG=True

# Models
STABLE_DIFFUSION_MODEL=runwayml/stable-diffusion-v1-5
WAV2LIP_MODEL_PATH=./models/checkpoints/wav2lip_gan.pth

# Processing
USE_GPU=True
GPU_MEMORY_FRACTION=0.8
MAX_FILE_SIZE=10485760
```

### Runtime Configuration

- Dynamic model loading
- Style configuration
- Processing parameters
- Output formatting

## Security Considerations

- File type validation
- File size limits
- Input sanitization
- Temporary file cleanup
- Rate limiting (configurable)

## Monitoring and Logging

- Structured logging with levels
- Task progress tracking
- Error handling and reporting
- Performance metrics collection
- Health check endpoints

## Deployment Options

### Docker Deployment

- Multi-stage builds for optimization
- GPU support with nvidia-docker
- Health checks
- Volume mounts for persistence

### Local Development

- Virtual environment setup
- Hot reloading for development
- Testing framework integration
- Development server configuration

## Extension Points

### Custom Models

- Plugin architecture for new models
- Model registration system
- Configuration-based model selection

### Custom Styles

- Runtime style registration
- Custom prompt templates
- Style parameter configuration

### Custom Animations

- Animation plugin system
- Custom expression definitions
- Timeline-based animation sequences

## Future Enhancements

- Real-time avatar streaming
- Multi-person avatar generation
- Advanced gesture recognition
- Voice cloning integration
- Mobile app support
'''

with open("animated-avatar-project/docs/architecture.md", "w") as f:
    f.write(architecture_content.strip())

print("Created docs/architecture.md")
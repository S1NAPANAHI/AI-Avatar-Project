# Create src/webapp/frontend/src/components/AvatarGenerator.js
avatar_generator_component = '''import React, { useState, useCallback } from 'react';
import styled from 'styled-components';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';
import { FaCloudUploadAlt, FaImage, FaPlay, FaDownload, FaRedo } from 'react-icons/fa';
import { toast } from 'react-toastify';

const Container = styled.div`
  display: flex;
  flex-direction: column;
  gap: 2rem;
  width: 100%;
`;

const StepIndicator = styled.div`
  display: flex;
  justify-content: center;
  gap: 1rem;
  margin-bottom: 2rem;
`;

const Step = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: 25px;
  background: ${props => props.active ? '#667eea' : '#e0e0e0'};
  color: ${props => props.active ? 'white' : '#666'};
  font-weight: 500;
  transition: all 0.3s ease;
`;

const Section = styled.div`
  display: ${props => props.show ? 'block' : 'none'};
  animation: fadeIn 0.5s ease-in-out;
  
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
  }
`;

const DropZone = styled.div`
  border: 3px dashed ${props => props.isDragActive ? '#667eea' : '#ccc'};
  border-radius: 15px;
  padding: 3rem;
  text-align: center;
  background: ${props => props.isDragActive ? 'rgba(102, 126, 234, 0.1)' : '#f9f9f9'};
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    border-color: #667eea;
    background: rgba(102, 126, 234, 0.05);
  }
`;

const UploadIcon = styled(FaCloudUploadAlt)`
  font-size: 3rem;
  color: #667eea;
  margin-bottom: 1rem;
`;

const Button = styled.button`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 0.75rem 2rem;
  border-radius: 25px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 600;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }
`;

const StyleSelector = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
`;

const StyleCard = styled.div`
  border: 2px solid ${props => props.selected ? '#667eea' : '#e0e0e0'};
  border-radius: 10px;
  padding: 1rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: ${props => props.selected ? 'rgba(102, 126, 234, 0.1)' : 'white'};
  
  &:hover {
    border-color: #667eea;
    transform: translateY(-2px);
  }
`;

const PreviewImage = styled.img`
  max-width: 100%;
  max-height: 300px;
  border-radius: 10px;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
`;

const ProgressBar = styled.div`
  width: 100%;
  height: 10px;
  background: #e0e0e0;
  border-radius: 5px;
  overflow: hidden;
  margin: 1rem 0;
  
  &::after {
    content: '';
    display: block;
    height: 100%;
    background: linear-gradient(90deg, #667eea, #764ba2);
    width: ${props => props.progress}%;
    transition: width 0.3s ease;
  }
`;

const ResultContainer = styled.div`
  text-align: center;
  padding: 2rem;
`;

const VideoPlayer = styled.video`
  max-width: 100%;
  max-height: 400px;
  border-radius: 10px;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
`;

function AvatarGenerator({ 
  currentStep, 
  setCurrentStep, 
  generatedAvatar, 
  animatedVideo,
  onAvatarGenerated, 
  onVideoGenerated, 
  onReset 
}) {
  const [uploadedImage, setUploadedImage] = useState(null);
  const [selectedStyle, setSelectedStyle] = useState('realistic');
  const [audioFile, setAudioFile] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState(0);

  const styles = [
    { id: 'realistic', name: 'Realistic', description: 'Natural, photorealistic style' },
    { id: 'artistic', name: 'Artistic', description: 'Painterly, artistic style' },
    { id: 'cartoon', name: 'Cartoon', description: 'Fun, animated character' },
    { id: 'anime', name: 'Anime', description: 'Japanese animation style' },
  ];

  const onDrop = useCallback((acceptedFiles) => {
    const file = acceptedFiles[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = () => setUploadedImage({ file, preview: reader.result });
      reader.readAsDataURL(file);
    }
  }, []);

  const onAudioDrop = useCallback((acceptedFiles) => {
    const file = acceptedFiles[0];
    if (file) {
      setAudioFile(file);
      toast.success('Audio file uploaded successfully!');
    }
  }, []);

  const { getRootProps: getImageRootProps, getInputProps: getImageInputProps, isDragActive: isImageDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.png', '.jpg', '.jpeg'] },
    multiple: false
  });

  const { getRootProps: getAudioRootProps, getInputProps: getAudioInputProps, isDragActive: isAudioDragActive } = useDropzone({
    onDrop: onAudioDrop,
    accept: { 'audio/*': ['.wav', '.mp3', '.m4a'] },
    multiple: false
  });

  const uploadImage = async () => {
    if (!uploadedImage) {
      toast.error('Please select an image first');
      return null;
    }

    const formData = new FormData();
    formData.append('file', uploadedImage.file);

    try {
      const response = await axios.post('/api/upload-image', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      return response.data.file_path;
    } catch (error) {
      toast.error('Failed to upload image');
      console.error('Upload error:', error);
      return null;
    }
  };

  const generateAvatar = async () => {
    setIsProcessing(true);
    setProgress(0);

    try {
      // Upload image
      setProgress(20);
      const imagePath = await uploadImage();
      if (!imagePath) {
        setIsProcessing(false);
        return;
      }

      // Generate avatar
      setProgress(40);
      const response = await axios.post('/api/generate-avatar', {
        image_path: imagePath,
        style: selectedStyle,
        preprocess: true
      });

      if (response.data.success) {
        setProgress(100);
        onAvatarGenerated({
          ...response.data,
          style: selectedStyle
        });
      } else {
        throw new Error(response.data.error || 'Avatar generation failed');
      }
    } catch (error) {
      toast.error('Failed to generate avatar: ' + error.message);
      console.error('Generation error:', error);
    } finally {
      setIsProcessing(false);
      setProgress(0);
    }
  };

  const animateAvatar = async () => {
    if (!audioFile) {
      toast.error('Please upload an audio file');
      return;
    }

    setIsProcessing(true);
    setProgress(0);

    try {
      // Upload audio
      setProgress(20);
      const formData = new FormData();
      formData.append('file', audioFile);
      
      const audioResponse = await axios.post('/api/upload-audio', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      // Create animation
      setProgress(50);
      const response = await axios.post('/api/animate-avatar', {
        avatar_path: generatedAvatar.avatar_path,
        audio_path: audioResponse.data.file_path,
        animation_type: 'talking',
        expression_style: 'natural',
        include_expressions: true
      });

      if (response.data.success) {
        setProgress(100);
        onVideoGenerated(response.data);
      } else {
        throw new Error(response.data.error || 'Animation failed');
      }
    } catch (error) {
      toast.error('Failed to create animation: ' + error.message);
      console.error('Animation error:', error);
    } finally {
      setIsProcessing(false);
      setProgress(0);
    }
  };

  return (
    <Container>
      <StepIndicator>
        <Step active={currentStep >= 1}>
          <FaImage /> Upload Image
        </Step>
        <Step active={currentStep >= 2}>
          <FaImage /> Generate Avatar
        </Step>
        <Step active={currentStep >= 3}>
          <FaPlay /> Create Animation
        </Step>
      </StepIndicator>

      {/* Step 1: Upload Image */}
      <Section show={currentStep === 1}>
        <h2>Upload Your Photo</h2>
        <p>Choose a clear photo of a person's face for best results</p>
        
        <DropZone {...getImageRootProps()} isDragActive={isImageDragActive}>
          <input {...getImageInputProps()} />
          <UploadIcon />
          <h3>Drag & drop an image, or click to browse</h3>
          <p>Supports: PNG, JPG, JPEG (Max 10MB)</p>
        </DropZone>

        {uploadedImage && (
          <div style={{ textAlign: 'center', marginTop: '2rem' }}>
            <PreviewImage src={uploadedImage.preview} alt="Uploaded" />
            <br />
            <h3>Select Avatar Style</h3>
            <StyleSelector>
              {styles.map(style => (
                <StyleCard
                  key={style.id}
                  selected={selectedStyle === style.id}
                  onClick={() => setSelectedStyle(style.id)}
                >
                  <h4>{style.name}</h4>
                  <p>{style.description}</p>
                </StyleCard>
              ))}
            </StyleSelector>
            
            <Button onClick={generateAvatar} disabled={isProcessing}>
              <FaImage /> Generate Avatar
            </Button>
          </div>
        )}

        {isProcessing && <ProgressBar progress={progress} />}
      </Section>

      {/* Step 2: Generated Avatar */}
      <Section show={currentStep === 2}>
        <ResultContainer>
          <h2>Your Avatar is Ready!</h2>
          {generatedAvatar && (
            <>
              <PreviewImage src={generatedAvatar.download_url} alt="Generated Avatar" />
              <p>Style: {generatedAvatar.style}</p>
              
              <div style={{ marginTop: '2rem' }}>
                <h3>Add Audio for Animation</h3>
                <p>Upload an audio file to create a talking avatar</p>
                
                <DropZone {...getAudioRootProps()} isDragActive={isAudioDragActive}>
                  <input {...getAudioInputProps()} />
                  <UploadIcon />
                  <h3>Drop audio file or click to browse</h3>
                  <p>Supports: WAV, MP3, M4A</p>
                </DropZone>

                {audioFile && (
                  <div style={{ margin: '1rem 0' }}>
                    <p>Audio: {audioFile.name}</p>
                    <Button onClick={animateAvatar} disabled={isProcessing}>
                      <FaPlay /> Create Animation
                    </Button>
                  </div>
                )}
              </div>

              <div style={{ marginTop: '2rem', display: 'flex', gap: '1rem', justifyContent: 'center' }}>
                <Button as="a" href={generatedAvatar.download_url} download>
                  <FaDownload /> Download Avatar
                </Button>
                <Button onClick={onReset}>
                  <FaRedo /> Start Over
                </Button>
              </div>
            </>
          )}
          
          {isProcessing && <ProgressBar progress={progress} />}
        </ResultContainer>
      </Section>

      {/* Step 3: Animated Video */}
      <Section show={currentStep === 3}>
        <ResultContainer>
          <h2>Your Animated Avatar!</h2>
          {animatedVideo && (
            <>
              <VideoPlayer controls>
                <source src={animatedVideo.download_url} type="video/mp4" />
                Your browser does not support video playback.
              </VideoPlayer>
              
              <div style={{ marginTop: '2rem', display: 'flex', gap: '1rem', justifyContent: 'center' }}>
                <Button as="a" href={animatedVideo.download_url} download>
                  <FaDownload /> Download Video
                </Button>
                <Button onClick={onReset}>
                  <FaRedo /> Create Another
                </Button>
              </div>
            </>
          )}
          
          {isProcessing && <ProgressBar progress={progress} />}
        </ResultContainer>
      </Section>
    </Container>
  );
}

export default AvatarGenerator;'''

with open("animated-avatar-project/src/webapp/frontend/src/components/AvatarGenerator.js", "w") as f:
    f.write(avatar_generator_component.strip())

print("Created src/webapp/frontend/src/components/AvatarGenerator.js")
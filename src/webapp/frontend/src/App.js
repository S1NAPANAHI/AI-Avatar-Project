import React, { useState } from 'react';
import styled from 'styled-components';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import AvatarGenerator from './components/AvatarGenerator';
import Header from './components/Header';
import Footer from './components/Footer';

const AppContainer = styled.div`
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
`;

const MainContent = styled.main`
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 2rem;
`;

const ContentCard = styled.div`
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
  padding: 2rem;
  width: 100%;
  max-width: 1200px;
  min-height: 600px;
`;

function App() {
  const [currentStep, setCurrentStep] = useState(1);
  const [generatedAvatar, setGeneratedAvatar] = useState(null);
  const [animatedVideo, setAnimatedVideo] = useState(null);

  const handleAvatarGenerated = (avatar) => {
    setGeneratedAvatar(avatar);
    setCurrentStep(2);
    toast.success('Avatar generated successfully!');
  };

  const handleVideoGenerated = (video) => {
    setAnimatedVideo(video);
    setCurrentStep(3);
    toast.success('Animation created successfully!');
  };

  const resetProcess = () => {
    setCurrentStep(1);
    setGeneratedAvatar(null);
    setAnimatedVideo(null);
  };

  return (
    <AppContainer>
      <Header />
      <MainContent>
        <ContentCard>
          <AvatarGenerator
            currentStep={currentStep}
            setCurrentStep={setCurrentStep}
            generatedAvatar={generatedAvatar}
            animatedVideo={animatedVideo}
            onAvatarGenerated={handleAvatarGenerated}
            onVideoGenerated={handleVideoGenerated}
            onReset={resetProcess}
          />
        </ContentCard>
      </MainContent>
      <Footer />
      <ToastContainer
        position="top-right"
        autoClose={5000}
        hideProgressBar={false}
        newestOnTop={false}
        closeOnClick
        rtl={false}
        pauseOnFocusLoss
        draggable
        pauseOnHover
      />
    </AppContainer>
  );
}

export default App;
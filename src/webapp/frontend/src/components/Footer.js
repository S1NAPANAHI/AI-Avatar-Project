import React from 'react';
import styled from 'styled-components';
import { FaHeart, FaCode, FaRocket } from 'react-icons/fa';

const FooterContainer = styled.footer`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 2rem;
  margin-top: 2rem;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  text-align: center;
  color: white;
`;

const FooterContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
  margin-bottom: 2rem;
`;

const FooterSection = styled.div`
  display: flex;
  flex-direction: column;
  gap: 1rem;
`;

const SectionTitle = styled.h3`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.2rem;
  margin-bottom: 0.5rem;
`;

const FeatureList = styled.ul`
  list-style: none;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
`;

const FeatureItem = styled.li`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  opacity: 0.9;
  
  &::before {
    content: "✨";
    font-size: 0.8rem;
  }
`;

const TechList = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
`;

const TechTag = styled.span`
  background: rgba(255, 255, 255, 0.2);
  padding: 0.3rem 0.8rem;
  border-radius: 15px;
  font-size: 0.9rem;
  font-weight: 500;
`;

const Copyright = styled.div`
  padding-top: 1rem;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  opacity: 0.8;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
`;

function Footer() {
  return (
    <FooterContainer>
      <FooterContent>
        <FooterSection>
          <SectionTitle>
            <FaRocket /> Features
          </SectionTitle>
          <FeatureList>
            <FeatureItem>AI-powered avatar generation</FeatureItem>
            <FeatureItem>Multiple artistic styles</FeatureItem>
            <FeatureItem>Lip-sync animation</FeatureItem>
            <FeatureItem>Facial expression control</FeatureItem>
            <FeatureItem>High-quality video output</FeatureItem>
            <FeatureItem>Easy-to-use interface</FeatureItem>
          </FeatureList>
        </FooterSection>
        
        <FooterSection>
          <SectionTitle>
            <FaCode /> Technology Stack
          </SectionTitle>
          <TechList>
            <TechTag>Stable Diffusion</TechTag>
            <TechTag>Wav2Lip</TechTag>
            <TechTag>FastAPI</TechTag>
            <TechTag>React</TechTag>
            <TechTag>PyTorch</TechTag>
            <TechTag>OpenCV</TechTag>
            <TechTag>Docker</TechTag>
          </TechList>
        </FooterSection>
        
        <FooterSection>
          <SectionTitle>
            <FaHeart /> Open Source
          </SectionTitle>
          <p>
            This project is built with love using open-source technologies. 
            Contribute on GitHub to help make AI avatar generation accessible to everyone!
          </p>
        </FooterSection>
      </FooterContent>
      
      <Copyright>
        Made with <FaHeart color="#ff6b6b" /> using open-source AI • © 2024 Animated Avatar Project
      </Copyright>
    </FooterContainer>
  );
}

export default Footer;
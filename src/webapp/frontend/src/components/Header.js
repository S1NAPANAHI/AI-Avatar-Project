import React from 'react';
import styled from 'styled-components';
import { FaRobot, FaGithub, FaInfoCircle } from 'react-icons/fa';

const HeaderContainer = styled.header`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
`;

const Logo = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: white;
  font-size: 1.5rem;
  font-weight: bold;
`;

const LogoIcon = styled(FaRobot)`
  font-size: 2rem;
  color: #fff;
`;

const Nav = styled.nav`
  display: flex;
  gap: 1rem;
  align-items: center;
`;

const NavLink = styled.a`
  color: white;
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  transition: all 0.3s ease;
  font-weight: 500;
  
  &:hover {
    background: rgba(255, 255, 255, 0.2);
    transform: translateY(-2px);
  }
`;

const Title = styled.h1`
  color: white;
  text-align: center;
  margin: 2rem 0;
  font-size: 2.5rem;
  font-weight: 300;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
`;

const Subtitle = styled.p`
  color: rgba(255, 255, 255, 0.9);
  text-align: center;
  font-size: 1.2rem;
  margin-bottom: 2rem;
  text-shadow: 0 1px 5px rgba(0, 0, 0, 0.3);
`;

function Header() {
  return (
    <>
      <HeaderContainer>
        <Logo>
          <LogoIcon />
          <span>AvatarAI</span>
        </Logo>
        
        <Nav>
          <NavLink href="#about">
            <FaInfoCircle /> About
          </NavLink>
          <NavLink href="https://github.com/yourusername/animated-avatar-project" target="_blank" rel="noopener noreferrer">
            <FaGithub /> GitHub
          </NavLink>
        </Nav>
      </HeaderContainer>
      
      <div style={{ padding: '0 2rem' }}>
        <Title>Animated Avatar Generator</Title>
        <Subtitle>
          Transform your photos into stunning AI-powered animated avatars with just a few clicks
        </Subtitle>
      </div>
    </>
  );
}

export default Header;
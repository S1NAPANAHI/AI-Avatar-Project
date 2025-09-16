# Create src/webapp/frontend/package.json
package_json_content = '''{
  "name": "animated-avatar-frontend",
  "version": "1.0.0",
  "description": "React frontend for the Animated Avatar Project",
  "private": true,
  "dependencies": {
    "@testing-library/jest-dom": "^5.16.4",
    "@testing-library/react": "^13.3.0",
    "@testing-library/user-event": "^13.5.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1",
    "axios": "^1.4.0",
    "react-dropzone": "^14.2.3",
    "react-router-dom": "^6.11.0",
    "styled-components": "^5.3.10",
    "react-icons": "^4.8.0",
    "react-toastify": "^9.1.3"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "eslintConfig": {
    "extends": [
      "react-app",
      "react-app/jest"
    ]
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  },
  "proxy": "http://localhost:8000"
}'''

with open("animated-avatar-project/src/webapp/frontend/package.json", "w") as f:
    f.write(package_json_content)

# Create src/webapp/frontend/public/index.html
index_html_content = '''<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <link rel="icon" href="%PUBLIC_URL%/favicon.ico" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#000000" />
    <meta name="description" content="AI-powered animated avatar generator" />
    <title>Animated Avatar Generator</title>
    <style>
      * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }
      
      body {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
          'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
          sans-serif;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
      }
      
      code {
        font-family: source-code-pro, Menlo, Monaco, Consolas, 'Courier New',
          monospace;
      }
    </style>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>'''

with open("animated-avatar-project/src/webapp/frontend/public/index.html", "w") as f:
    f.write(index_html_content)

# Create src/webapp/frontend/src/App.js
app_js_content = '''import React, { useState } from 'react';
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

export default App;'''

with open("animated-avatar-project/src/webapp/frontend/src/App.js", "w") as f:
    f.write(app_js_content)

# Create src/webapp/frontend/src/index.js
index_js_content = '''import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);'''

with open("animated-avatar-project/src/webapp/frontend/src/index.js", "w") as f:
    f.write(index_js_content)

print("Created React frontend package.json, index.html, App.js, and index.js")
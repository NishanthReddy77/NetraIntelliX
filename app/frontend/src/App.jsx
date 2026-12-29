import React, { useState } from 'react';
import Header from './components/Header';
import Footer from './components/Footer';
import LandingPage from './pages/LandingPage';
import ScreeningPage from './pages/ScreeningPage';
import ResultPage from './pages/ResultPage';
import HistoryPage from './pages/HistoryPage';
import MetricsPage from './pages/MetricsPage';
import AboutPage from './pages/AboutPage';

export default function App() {
  const [activeTab, setActiveTab] = useState('landing');
  const [currentResult, setCurrentResult] = useState(null);

  const handleScreeningComplete = (result) => {
    setCurrentResult(result);
    setActiveTab('result');
  };

  const handleSelectHistoryResult = (result) => {
    setCurrentResult(result);
    setActiveTab('result');
  };

  return (
    <div className="app-wrapper">
      <Header activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="main-content">
        {activeTab === 'landing' && <LandingPage setActiveTab={setActiveTab} />}
        {activeTab === 'screening' && <ScreeningPage onScreeningComplete={handleScreeningComplete} />}
        {activeTab === 'result' && (
          <ResultPage
            result={currentResult}
            onBack={() => setActiveTab('screening')}
            onReviewSubmitted={(updatedReview) => {
              if (currentResult) {
                setCurrentResult({ ...currentResult, review: updatedReview });
              }
            }}
          />
        )}
        {activeTab === 'history' && <HistoryPage onSelectResult={handleSelectHistoryResult} />}
        {activeTab === 'metrics' && <MetricsPage />}
        {activeTab === 'about' && <AboutPage />}
      </main>

      <Footer />
    </div>
  );
}

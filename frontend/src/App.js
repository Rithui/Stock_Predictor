import React, { useState, useEffect } from 'react';
import './App.css';
import Dashboard from './components/Dashboard';
import PredictionPanel from './components/PredictionPanel';
import CompanyComparison from './components/CompanyComparison';
import AIAssistant from './components/AIAssistance';
import { checkHealth, getCompanies } from './services/api';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [apiStatus, setApiStatus] = useState('checking');
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    initializeApp();
  }, []);

  const initializeApp = async () => {
    try {
      const [healthResult, companiesResult] = await Promise.all([
        checkHealth().catch(() => ({ status: 'error' })),
        getCompanies().catch(() => ({ companies: [] }))
      ]);
      
      setApiStatus(healthResult.status === 'healthy' ? 'connected' : 'error');
      setCompanies(companiesResult.companies || []);
    } catch (error) {
      setApiStatus('error');
    } finally {
      setLoading(false);
    }
  };

  const renderContent = () => {
    if (loading) {
      return (
        <div className="loading-screen">
          <div className="spinner-large"></div>
          <p>Loading application...</p>
        </div>
      );
    }

    switch (activeTab) {
      case 'dashboard':
        return <Dashboard companies={companies} />;
      
      case 'predictions':
        return (
          <div className="page-content">
            <div className="page-header-section">
              <h1 className="page-title">Stock Predictions</h1>
              <p className="page-subtitle">AI-powered price predictions and recommendations</p>
            </div>
            <div className="predictions-grid">
              {companies.map(company => (
                <PredictionPanel 
                  key={company.symbol} 
                  symbol={company.symbol} 
                  companyName={company.name} 
                />
              ))}
            </div>
          </div>
        );
      
      case 'compare':
        return (
          <div className="page-content">
            <div className="page-header-section">
              <h1 className="page-title">Compare Stocks</h1>
              <p className="page-subtitle">Side-by-side performance comparison</p>
            </div>
            <CompanyComparison companies={companies} />
          </div>
        );
      
      case 'insights':
        return <AIAssistant />;
      
      default:
        return <Dashboard companies={companies} />;
    }
  };

  return (
    <div className="app">
      {/* Top Navigation Bar */}
      <header className="navbar">
        <div className="navbar-brand">
          <div className="brand-icon">📈</div>
          <div className="brand-text">
            <h1>Indian IT Stock Predictor</h1>
            <p>AI-Powered Analysis Platform</p>
          </div>
        </div>
        
        <div className="navbar-status">
          <div className={`status-badge ${apiStatus}`}>
            <span className="status-indicator"></span>
            <span className="status-text">
              {apiStatus === 'connected' ? 'API Connected' : 
               apiStatus === 'error' ? 'API Offline' : 
               'Connecting...'}
            </span>
          </div>
        </div>
      </header>

      {/* Tab Navigation */}
      <nav className="tab-navigation">
        <div className="tab-container">
          <button
            className={`tab-button ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <span className="tab-icon">📊</span>
            <span className="tab-label">Dashboard</span>
          </button>
          
          <button
            className={`tab-button ${activeTab === 'predictions' ? 'active' : ''}`}
            onClick={() => setActiveTab('predictions')}
          >
            <span className="tab-icon">📈</span>
            <span className="tab-label">Predictions</span>
          </button>
          
          <button
            className={`tab-button ${activeTab === 'compare' ? 'active' : ''}`}
            onClick={() => setActiveTab('compare')}
          >
            <span className="tab-icon">🔄</span>
            <span className="tab-label">Compare</span>
          </button>
          
          <button
            className={`tab-button ${activeTab === 'insights' ? 'active' : ''}`}
            onClick={() => setActiveTab('insights')}
          >
            <span className="tab-icon">🤖</span>
            <span className="tab-label">AI Insights</span>
          </button>
        </div>
      </nav>

      {/* Main Content Area */}
      <main className="main-container">
        {renderContent()}
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <div className="footer-content">
          <p className="footer-text">
            &copy; 2024 Indian IT Stock Predictor. All rights reserved.
          </p>
          <p className="footer-info">
            Tracking: {companies.map(c => c.name.split(' ')[0]).join(', ')} | 
            Data updates daily at 4:00 PM IST
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
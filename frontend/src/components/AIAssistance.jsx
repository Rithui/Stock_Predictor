import React, { useState } from 'react';
import { sendQuery } from '../services/api';

const AIAssistant = () => {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const sampleQueries = [
    'Show me technical indicators for HCL Technologies',
    'Which company performed best this month?',
    'Compare TCS and Infosys',
    "What's the best time to buy Wipro?",
    'Show trend analysis for Tech Mahindra',
  ];

  const handleQuerySubmit = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const result = await sendQuery(query);
      setResponse(result);
      setQuery('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSampleQuery = (sampleQuery) => {
    setQuery(sampleQuery);
  };

  const renderResponse = (data) => {
    if (data.error) {
      return (
        <div style={{ background: '#fee', padding: '20px', borderRadius: '12px', border: '2px solid #ef4444' }}>
          <h3 style={{ color: '#ef4444' }}>Error</h3>
          <p>{data.error}</p>
          {data.suggestion && <p style={{ marginTop: '12px', fontStyle: 'italic' }}>{data.suggestion}</p>}
        </div>
      );
    }

    if (data.company && data.moving_averages) {
      return (
        <div className="technical-response">
          <h3>{data.company} - Technical Indicators</h3>
          <p className="price">₹{data.current_price?.toFixed(2)}</p>
          <p style={{ color: '#6b7280', marginBottom: '20px' }}>{data.date}</p>

          <div className="indicators-grid">
            <div className="indicator-section">
              <h4>Moving Averages</h4>
              <ul>
                <li>MA(5): ₹{data.moving_averages?.ma_5?.toFixed(2) || 'N/A'}</li>
                <li>MA(20): ₹{data.moving_averages?.ma_20?.toFixed(2) || 'N/A'}</li>
                <li>MA(50): ₹{data.moving_averages?.ma_50?.toFixed(2) || 'N/A'}</li>
              </ul>
            </div>

            <div className="indicator-section">
              <h4>Oscillators</h4>
              <ul>
                <li>RSI: {data.oscillators?.rsi?.toFixed(2) || 'N/A'}</li>
                <li>MACD: {data.oscillators?.macd?.toFixed(4) || 'N/A'}</li>
              </ul>
            </div>

            <div className="indicator-section">
              <h4>Volatility</h4>
              <ul>
                <li>ATR: {data.volatility?.atr?.toFixed(2) || 'N/A'}</li>
                <li>Volatility: {data.volatility?.value?.toFixed(4) || 'N/A'}</li>
              </ul>
            </div>
          </div>

          {data.insights && data.insights.length > 0 && (
            <div className="insights">
              <h4>AI Insights</h4>
              <ul>
                {data.insights.map((insight, index) => (
                  <li key={index}>{insight}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      );
    }

    return (
      <pre style={{ background: '#f3f4f6', padding: '20px', borderRadius: '12px', overflow: 'auto' }}>
        {JSON.stringify(data, null, 2)}
      </pre>
    );
  };

  return (
    <div className="ai-assistant-wrapper">
      <div className="chat-container">
        <div className="chat-header">
          <div className="chat-title">
            <h2>🤖 AI Stock Assistant</h2>
            <p>Ask questions about Indian IT stocks</p>
          </div>
        </div>

        <div className="chat-messages">
          {!response && !loading && (
            <div style={{ textAlign: 'center', padding: '60px 20px', color: '#9ca3af' }}>
              <div style={{ fontSize: '64px', marginBottom: '20px' }}>💬</div>
              <h3>Ask me anything about stocks</h3>
              <p>Select a sample query below or type your own question</p>
            </div>
          )}

          {loading && (
            <div className="prediction-loading">
              <div className="spinner-small"></div>
              <p>Processing your query...</p>
            </div>
          )}

          {response && !loading && (
            <div className="message">
              {renderResponse(response)}
            </div>
          )}

          {error && (
            <div style={{ background: '#fee', padding: '16px', borderRadius: '8px', color: '#ef4444' }}>
              Error: {error}
            </div>
          )}
        </div>

        <div className="chat-input-container">
          <form onSubmit={handleQuerySubmit} className="chat-form">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask me anything..."
              disabled={loading}
              className="chat-input"
            />
            <button type="submit" disabled={loading || !query.trim()} className="send-btn">
              {loading ? '⏳' : '➤'}
            </button>
          </form>
        </div>
      </div>

      <div className="sample-queries">
        <h4>💡 Sample Questions</h4>
        <div className="query-buttons">
          {sampleQueries.map((sq, index) => (
            <button
              key={index}
              onClick={() => handleSampleQuery(sq)}
              disabled={loading}
              className="sample-query-btn"
            >
              {sq}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AIAssistant;
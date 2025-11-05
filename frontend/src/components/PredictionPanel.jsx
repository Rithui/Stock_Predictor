import React, { useState } from 'react';
import { getRecommendation } from '../services/api';

const PredictionPanel = ({ symbol, companyName }) => {
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [days, setDays] = useState(7);

  const loadPrediction = async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await getRecommendation(symbol);
      setPrediction(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getRecommendationColor = (rec) => {
    if (rec === 'BUY') return '#10b981';
    if (rec === 'SELL') return '#ef4444';
    return '#f59e0b';
  };

  const getRecommendationIcon = (rec) => {
    if (rec === 'BUY') return '📈';
    if (rec === 'SELL') return '📉';
    return '➡️';
  };

  return (
    <div className="prediction-panel-card">
      {/* Header */}
      <div className="prediction-header">
        <h3>{companyName || symbol}</h3>
        <span className="prediction-symbol">{symbol}</span>
      </div>
      
      {/* Controls */}
      <div className="prediction-controls">
        <div className="control-group">
          <label>Prediction Period</label>
          <select value={days} onChange={(e) => setDays(Number(e.target.value))}>
            <option value={7}>1 Week</option>
            <option value={14}>2 Weeks</option>
            <option value={30}>1 Month</option>
            <option value={90}>3 Months</option>
          </select>
        </div>
        <button 
          onClick={loadPrediction} 
          disabled={loading}
          className="analyze-btn"
        >
          {loading ? '⏳ Analyzing...' : '🔍 Analyze'}
        </button>
      </div>

      {/* Loading State */}
      {loading && (
        <div className="prediction-loading">
          <div className="spinner-small"></div>
          <p>Analyzing market data...</p>
        </div>
      )}

      {/* Error State */}
      {error && !loading && (
        <div style={{ 
          background: '#fee2e2', 
          padding: '16px', 
          borderRadius: '8px', 
          color: '#991b1b',
          border: '1px solid #fca5a5'
        }}>
          ⚠️ {error}
        </div>
      )}

      {/* Prediction Results */}
      {prediction && !loading && (
        <div className="prediction-result-card">
          {/* Recommendation Badge */}
          <div 
            className="recommendation-badge-large"
            style={{ backgroundColor: getRecommendationColor(prediction.recommendation) }}
          >
            <span className="rec-icon">{getRecommendationIcon(prediction.recommendation)}</span>
            <span className="rec-text">{prediction.recommendation}</span>
          </div>

          {/* Metrics Grid */}
          <div className="prediction-metrics">
            <div className="metric-card">
              <span className="metric-label">Current Price</span>
              <span className="metric-value">
                ₹{prediction.current_price?.toFixed(2) || 'N/A'}
              </span>
            </div>

            <div className="metric-card">
              <span className="metric-label">Confidence</span>
              <span className="metric-value">
                {Math.abs(prediction.score || 0)}/5
              </span>
            </div>

            <div className="metric-card">
              <span className="metric-label">Signal Strength</span>
              <span className="metric-value">
                {Math.abs(prediction.score || 0) >= 3 ? 'Strong' : 
                 Math.abs(prediction.score || 0) >= 2 ? 'Moderate' : 'Weak'}
              </span>
            </div>
          </div>

          {/* Explanation */}
          <div className="prediction-explanation">
            <h4>📊 Analysis Summary</h4>
            <p>
              Based on technical analysis, our AI recommends to <strong>{prediction.recommendation}</strong> {prediction.company || companyName}.
            </p>
            <ul>
              {prediction.score >= 2 && <li>✅ Strong bullish signals detected</li>}
              {prediction.score <= -2 && <li>⚠️ Strong bearish signals detected</li>}
              {Math.abs(prediction.score) < 2 && <li>ℹ️ Market shows neutral signals</li>}
              {prediction.indicators?.oscillators?.rsi && (
                <li>RSI: {prediction.indicators.oscillators.rsi.toFixed(2)}</li>
              )}
              {prediction.indicators?.oscillators?.macd !== undefined && 
               prediction.indicators?.oscillators?.signal_line !== undefined && (
                <li>
                  MACD: {prediction.indicators.oscillators.macd > prediction.indicators.oscillators.signal_line ? 'Bullish ✅' : 'Bearish ⚠️'}
                </li>
              )}
            </ul>
          </div>
        </div>
      )}

      {/* Placeholder */}
      {!prediction && !loading && !error && (
        <div className="prediction-placeholder">
          <div className="placeholder-icon">📊</div>
          <div className="placeholder-content">
            <p>Click "Analyze" to get AI-powered recommendation for {companyName || symbol}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default PredictionPanel;
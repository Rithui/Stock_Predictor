import React, { useState, useEffect } from 'react';
import { compareCompanies, getPerformance } from '../services/api';

const CompanyComparison = ({ companies, period = 30 }) => {
  const [comparison, setComparison] = useState([]);
  const [performance, setPerformance] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadComparison();
  }, [companies, period]);

  const loadComparison = async () => {
    if (!companies || companies.length === 0) return;

    setLoading(true);
    setError(null);

    try {
      const symbols = companies.map(c => c.symbol);
      const [compResult, perfResult] = await Promise.all([
        compareCompanies(symbols),
        getPerformance(period)
      ]);
      
      setComparison(compResult.comparison || []);
      setPerformance(perfResult);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getRSIStatus = (rsi) => {
    if (!rsi || isNaN(rsi)) return { text: 'N/A', class: 'neutral' };
    if (rsi > 70) return { text: 'Overbought', class: 'overbought' };
    if (rsi < 30) return { text: 'Oversold', class: 'oversold' };
    return { text: 'Neutral', class: 'neutral' };
  };

  if (loading) {
    return (
      <div className="prediction-loading">
        <div className="spinner-small"></div>
        <p>Loading comparison data...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ textAlign: 'center', padding: '40px', color: '#ef4444' }}>
        <p>Failed to load comparison: {error}</p>
        <button onClick={loadComparison} className="analyze-btn" style={{ marginTop: '16px' }}>
          Retry
        </button>
      </div>
    );
  }

  if (!comparison || comparison.length === 0) {
    return (
      <div style={{ textAlign: 'center', padding: '40px', color: '#6b7280' }}>
        <p>No comparison data available</p>
      </div>
    );
  }

  return (
    <div className="comparison-wrapper">
      {/* Comparison Cards Grid */}
      <div className="comparison-cards-grid">
        {comparison.map((company, index) => {
          const companyInfo = companies.find(c => c.symbol === company.symbol);
          const perfData = performance?.performance?.find(p => p.symbol === company.symbol);
          const rsiStatus = getRSIStatus(company.rsi);
          const rank = performance?.performance?.findIndex(p => p.symbol === company.symbol) + 1 || index + 1;
          
          return (
            <div key={index} className="comparison-card-modern">
              {/* Rank Badge */}
              <div className="card-rank">
                {rank === 1 ? '🥇' : rank === 2 ? '🥈' : rank === 3 ? '🥉' : `#${rank}`}
              </div>
              
              {/* Company Header */}
              <div className="card-company-header">
                <h3>{companyInfo?.name || company.symbol}</h3>
                <span className="card-symbol">{company.symbol}</span>
              </div>

              {/* Price Section */}
              <div className="card-price-section">
                <div className="current-price">
                  ₹{company.close.toFixed(2)}
                </div>
                {perfData && (
                  <div className={`price-change-badge ${perfData.change_percent >= 0 ? 'positive' : 'negative'}`}>
                    {perfData.change_percent >= 0 ? '▲' : '▼'} {Math.abs(perfData.change_percent).toFixed(2)}%
                  </div>
                )}
              </div>

              {/* Metrics */}
              <div className="card-metrics">
                {company.rsi && (
                  <div className="metric-row">
                    <span className="metric-label">RSI</span>
                    <div>
                      <span className={`metric-value ${rsiStatus.class}`}>
                        {company.rsi.toFixed(2)}
                      </span>
                      <span className="metric-status"> ({rsiStatus.text})</span>
                    </div>
                  </div>
                )}

                {company.daily_return !== null && company.daily_return !== undefined && (
                  <div className="metric-row">
                    <span className="metric-label">Daily Change</span>
                    <span className={`metric-value ${company.daily_return >= 0 ? 'positive' : 'negative'}`}>
                      {company.daily_return >= 0 ? '+' : ''}{(company.daily_return * 100).toFixed(2)}%
                    </span>
                  </div>
                )}

                {perfData && (
                  <div className="metric-row">
                    <span className="metric-label">Period Return</span>
                    <span className={`metric-value ${perfData.change_percent >= 0 ? 'positive' : 'negative'}`}>
                      {perfData.change_percent >= 0 ? '+' : ''}{perfData.change_percent.toFixed(2)}%
                    </span>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default CompanyComparison;
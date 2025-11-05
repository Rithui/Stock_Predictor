import React, { useState, useEffect } from 'react';
import { getTechnicalIndicators } from '../services/api';

const InsightsCard = ({ symbol }) => {
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (symbol) {
      loadInsights();
    }
  }, [symbol]);

  const loadInsights = async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await getTechnicalIndicators(symbol);
      setInsights(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getRSIStatus = (rsi) => {
    if (!rsi || isNaN(rsi)) return { text: 'N/A', color: '#6b7280' };
    if (rsi > 70) return { text: 'Overbought', color: '#ef4444' };
    if (rsi < 30) return { text: 'Oversold', color: '#10b981' };
    return { text: 'Neutral', color: '#f59e0b' };
  };

  if (loading) {
    return (
      <div className="prediction-loading">
        <div className="spinner-small"></div>
        <p>Loading insights...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ textAlign: 'center', padding: '40px', color: '#ef4444' }}>
        <p>Failed to load insights</p>
        <button onClick={loadInsights} className="analyze-btn" style={{ marginTop: '16px', fontSize: '12px', padding: '8px 16px' }}>
          Retry
        </button>
      </div>
    );
  }

  if (!insights) {
    return (
      <div style={{ textAlign: 'center', padding: '40px', color: '#6b7280' }}>
        <p>No insights available</p>
      </div>
    );
  }

  const rsiStatus = getRSIStatus(insights.oscillators?.rsi);

  return (
    <div className="insights-card-content">
      {/* Current Price */}
      <div style={{ 
        textAlign: 'center', 
        padding: '24px', 
        background: 'linear-gradient(135deg, #4f46e5 0%, #06b6d4 100%)',
        borderRadius: '12px',
        marginBottom: '20px',
        color: 'white'
      }}>
        <div style={{ fontSize: '12px', opacity: '0.9', marginBottom: '8px', textTransform: 'uppercase', letterSpacing: '1px' }}>
          Current Price
        </div>
        <div style={{ fontSize: '40px', fontWeight: '800', marginBottom: '4px' }}>
          ₹{insights.current_price?.toFixed(2) || 'N/A'}
        </div>
        <div style={{ fontSize: '13px', opacity: '0.9' }}>
          {insights.date}
        </div>
      </div>

      {/* Key Metrics */}
      <div style={{ display: 'grid', gap: '12px', marginBottom: '20px' }}>
        {/* RSI */}
        {insights.oscillators?.rsi && (
          <div style={{ 
            background: '#f8fafc', 
            padding: '16px', 
            borderRadius: '8px',
            border: '2px solid #e2e8f0',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
          }}>
            <div>
              <div style={{ fontSize: '12px', color: '#64748b', marginBottom: '4px', fontWeight: '600' }}>
                RSI (14)
              </div>
              <div style={{ fontSize: '24px', fontWeight: '800', color: rsiStatus.color }}>
                {insights.oscillators.rsi.toFixed(2)}
              </div>
            </div>
            <div style={{ 
              padding: '6px 12px', 
              background: rsiStatus.color, 
              color: 'white', 
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: '700'
            }}>
              {rsiStatus.text}
            </div>
          </div>
        )}

        {/* MA(20) */}
        {insights.moving_averages?.ma_20 && (
          <div style={{ 
            background: '#f8fafc', 
            padding: '16px', 
            borderRadius: '8px',
            border: '2px solid #e2e8f0'
          }}>
            <div style={{ fontSize: '12px', color: '#64748b', marginBottom: '4px', fontWeight: '600' }}>
              MA(20)
            </div>
            <div style={{ fontSize: '24px', fontWeight: '800', color: '#1e293b' }}>
              ₹{insights.moving_averages.ma_20.toFixed(2)}
            </div>
            <div style={{ fontSize: '11px', color: '#64748b', marginTop: '4px' }}>
              {insights.current_price > insights.moving_averages.ma_20 ? 
                '📈 Price above MA(20)' : '📉 Price below MA(20)'}
            </div>
          </div>
        )}

        {/* Volatility */}
        {insights.volatility?.value && (
          <div style={{ 
            background: '#f8fafc', 
            padding: '16px', 
            borderRadius: '8px',
            border: '2px solid #e2e8f0'
          }}>
            <div style={{ fontSize: '12px', color: '#64748b', marginBottom: '4px', fontWeight: '600' }}>
              Volatility (20-day)
            </div>
            <div style={{ fontSize: '24px', fontWeight: '800', color: '#1e293b' }}>
              {insights.volatility.value.toFixed(2)}
            </div>
          </div>
        )}
      </div>

      {/* AI Insights */}
      {insights.insights && insights.insights.length > 0 && (
        <div style={{ 
          background: 'linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%)',
          padding: '16px',
          borderRadius: '12px',
          border: '2px solid #86efac'
        }}>
          <h4 style={{ fontSize: '14px', fontWeight: '700', color: '#065f46', marginBottom: '12px' }}>
            💡 Key Insights
          </h4>
          <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
            {insights.insights.slice(0, 3).map((insight, index) => (
              <li key={index} style={{ 
                fontSize: '13px', 
                color: '#064e3b', 
                marginBottom: '8px',
                paddingLeft: '20px',
                position: 'relative',
                lineHeight: '1.5'
              }}>
                <span style={{ position: 'absolute', left: '0', top: '0' }}>•</span>
                {insight}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Quick Stats */}
      <div style={{ 
        marginTop: '20px', 
        paddingTop: '20px', 
        borderTop: '2px solid #e2e8f0',
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '12px',
        fontSize: '12px'
      }}>
        {insights.oscillators?.macd !== undefined && (
          <div>
            <div style={{ color: '#64748b', marginBottom: '4px' }}>MACD</div>
            <div style={{ fontWeight: '700', color: '#1e293b' }}>
              {insights.oscillators.macd.toFixed(4)}
            </div>
          </div>
        )}
        {insights.volatility?.atr && (
          <div>
            <div style={{ color: '#64748b', marginBottom: '4px' }}>ATR</div>
            <div style={{ fontWeight: '700', color: '#1e293b' }}>
              {insights.volatility.atr.toFixed(2)}
            </div>
          </div>
        )}
        {insights.daily_return !== null && insights.daily_return !== undefined && (
          <div>
            <div style={{ color: '#64748b', marginBottom: '4px' }}>Daily Return</div>
            <div style={{ fontWeight: '700', color: insights.daily_return >= 0 ? '#10b981' : '#ef4444' }}>
              {(insights.daily_return * 100).toFixed(2)}%
            </div>
          </div>
        )}
        {insights.moving_averages?.ma_50 && (
          <div>
            <div style={{ color: '#64748b', marginBottom: '4px' }}>MA(50)</div>
            <div style={{ fontWeight: '700', color: '#1e293b' }}>
              ₹{insights.moving_averages.ma_50.toFixed(2)}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default InsightsCard;
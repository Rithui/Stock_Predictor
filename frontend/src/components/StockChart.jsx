import React, { useState, useEffect } from 'react';
import { getHistoricalData } from '../services/api';

const StockChart = ({ symbol, days = 30 }) => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadChartData();
  }, [symbol, days]);

  const loadChartData = async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await getHistoricalData(symbol, days);
      setData(result.data || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="chart-loading">
        <div className="spinner-small"></div>
        <p>Loading chart...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="chart-error">
        <p>❌ Failed to load chart: {error}</p>
        <button onClick={loadChartData} className="retry-btn-small">Retry</button>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="chart-no-data">
        <p>No data available for chart</p>
      </div>
    );
  }

  // Simple SVG chart
  const maxPrice = Math.max(...data.map(d => d.close));
  const minPrice = Math.min(...data.map(d => d.close));
  const priceRange = maxPrice - minPrice;

  const getY = (price) => {
    return ((maxPrice - price) / priceRange) * 200 + 20;
  };

  const getX = (index) => {
    return (index / (data.length - 1)) * 800 + 50;
  };

  const pathData = data.map((d, i) => {
    const x = getX(i);
    const y = getY(d.close);
    return i === 0 ? `M ${x} ${y}` : `L ${x} ${y}`;
  }).join(' ');

  return (
    <div className="stock-chart">
      <div className="chart-header">
        <h3>📈 {symbol} - Price Chart</h3>
        <div className="chart-info">
          <span>Latest: ₹{data[data.length - 1]?.close.toFixed(2)}</span>
          <span className={data[data.length - 1]?.close >= data[0]?.close ? 'positive' : 'negative'}>
            {((data[data.length - 1]?.close - data[0]?.close) / data[0]?.close * 100).toFixed(2)}%
          </span>
        </div>
      </div>

      <svg viewBox="0 0 900 300" className="chart-svg">
        {/* Grid lines */}
        <line x1="50" y1="20" x2="50" y2="220" stroke="#ddd" strokeWidth="1" />
        <line x1="50" y1="220" x2="850" y2="220" stroke="#ddd" strokeWidth="1" />

        {/* Price line */}
        <path
          d={pathData}
          fill="none"
          stroke="#4CAF50"
          strokeWidth="2"
        />

        {/* Area fill */}
        <path
          d={`${pathData} L ${getX(data.length - 1)} 220 L 50 220 Z`}
          fill="rgba(76, 175, 80, 0.1)"
        />

        {/* Data points */}
        {data.map((d, i) => {
          if (i % Math.ceil(data.length / 10) === 0 || i === data.length - 1) {
            return (
              <g key={i}>
                <circle
                  cx={getX(i)}
                  cy={getY(d.close)}
                  r="4"
                  fill="#4CAF50"
                />
                <text
                  x={getX(i)}
                  y="240"
                  textAnchor="middle"
                  fontSize="10"
                  fill="#666"
                >
                  {new Date(d.date).toLocaleDateString('en-IN', { month: 'short', day: 'numeric' })}
                </text>
              </g>
            );
          }
          return null;
        })}

        {/* Y-axis labels */}
        <text x="30" y="25" textAnchor="end" fontSize="10" fill="#666">
          ₹{maxPrice.toFixed(0)}
        </text>
        <text x="30" y="225" textAnchor="end" fontSize="10" fill="#666">
          ₹{minPrice.toFixed(0)}
        </text>
      </svg>

      <div className="chart-stats">
        <div className="stat">
          <span className="stat-label">High</span>
          <span className="stat-value">₹{maxPrice.toFixed(2)}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Low</span>
          <span className="stat-value">₹{minPrice.toFixed(2)}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Volume (Avg)</span>
          <span className="stat-value">
            {(data.reduce((sum, d) => sum + d.volume, 0) / data.length / 1000000).toFixed(2)}M
          </span>
        </div>
      </div>
    </div>
  );
};

export default StockChart;
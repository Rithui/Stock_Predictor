import React, { useState, useEffect } from 'react';
import { getPerformance } from '../services/api';
import StockChart from './StockChart';
import InsightsCard from './InsightsCard';
import CompanyComparison from './CompanyComparison';

const Dashboard = ({ companies }) => {
  const [performance, setPerformance] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedPeriod, setSelectedPeriod] = useState(30);
  const [selectedCompany, setSelectedCompany] = useState('TCS.NS');

  useEffect(() => {
    if (companies && companies.length > 0 && !selectedCompany) {
      setSelectedCompany(companies[0].symbol);
    }
  }, [companies, selectedCompany]);

  useEffect(() => {
    loadPerformance();
  }, [selectedPeriod]);

  const loadPerformance = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const data = await getPerformance(selectedPeriod);
      setPerformance(data);
    } catch (err) {
      setError(err.message);
      console.error('Failed to load performance:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading && !performance) {
    return (
      <div className="loading-screen">
        <div className="spinner-large"></div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  if (error && !performance) {
    return (
      <div className="dashboard-card" style={{ textAlign: 'center', padding: '60px 20px' }}>
        <div style={{ fontSize: '48px', marginBottom: '16px' }}>⚠️</div>
        <h3 style={{ marginBottom: '12px' }}>Failed to Load Dashboard</h3>
        <p style={{ color: '#6b7280', marginBottom: '20px' }}>{error}</p>
        <button onClick={loadPerformance} className="analyze-btn">
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="page-content">
      {/* Dashboard Header with Controls */}
      <div className="dashboard-card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', gap: '20px', flexWrap: 'wrap', alignItems: 'flex-end' }}>
          <div className="control-group" style={{ minWidth: '200px' }}>
            <label>Time Period</label>
            <select 
              value={selectedPeriod} 
              onChange={(e) => setSelectedPeriod(Number(e.target.value))}
              style={{ width: '100%' }}
            >
              <option value={7}>Last 7 Days</option>
              <option value={30}>Last 30 Days</option>
              <option value={90}>Last 90 Days</option>
              <option value={180}>Last 6 Months</option>
              <option value={365}>Last Year</option>
            </select>
          </div>
          
          <div className="control-group" style={{ minWidth: '250px' }}>
            <label>Select Company</label>
            <select 
              value={selectedCompany} 
              onChange={(e) => setSelectedCompany(e.target.value)}
              style={{ width: '100%' }}
            >
              {companies.map(company => (
                <option key={company.symbol} value={company.symbol}>
                  {company.name}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Top Performer Banner */}
      {performance && performance.best_performer && (
        <div 
          className="dashboard-card" 
          style={{ 
            marginBottom: '24px', 
            background: 'linear-gradient(135deg, #fef3c7 0%, #fde68a 100%)',
            border: '2px solid #fbbf24'
          }}
        >
          <div style={{ textAlign: 'center' }}>
            <h3 style={{ fontSize: '18px', color: '#92400e', marginBottom: '16px', fontWeight: '700' }}>
              🏆 Top Performer - Last {selectedPeriod} Days
            </h3>
            <div style={{ padding: '20px' }}>
              <h4 style={{ fontSize: '28px', fontWeight: '800', color: '#1e293b', marginBottom: '12px' }}>
                {performance.best_performer.symbol}
              </h4>
              <div style={{ 
                fontSize: '56px', 
                fontWeight: '900', 
                color: '#10b981', 
                margin: '16px 0',
                textShadow: '0 2px 4px rgba(0,0,0,0.1)'
              }}>
                +{performance.best_performer.change_percent.toFixed(2)}%
              </div>
              <div style={{ fontSize: '20px', color: '#475569', fontWeight: '600' }}>
                ₹{performance.best_performer.start_price.toFixed(2)} → ₹{performance.best_performer.end_price.toFixed(2)}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Main Content Grid */}
      <div style={{ 
        display: 'grid', 
        gridTemplateColumns: 'repeat(auto-fit, minmax(500px, 1fr))', 
        gap: '24px', 
        marginBottom: '24px' 
      }}>
        {/* Stock Chart */}
        <div className="dashboard-card" style={{ gridColumn: 'span 2' }}>
          <h3 style={{ fontSize: '18px', fontWeight: '700', marginBottom: '20px', color: '#1e293b' }}>
            📈 Price Chart
          </h3>
          <StockChart symbol={selectedCompany} days={selectedPeriod} />
        </div>

        {/* Insights Card */}
        <div className="dashboard-card">
          <h3 style={{ fontSize: '18px', fontWeight: '700', marginBottom: '20px', color: '#1e293b' }}>
            💡 AI Insights
          </h3>
          <InsightsCard symbol={selectedCompany} />
        </div>
      </div>

      {/* Company Comparison */}
      <div className="dashboard-card">
        <h3 style={{ fontSize: '20px', fontWeight: '700', marginBottom: '20px', color: '#1e293b' }}>
          🔄 Company Comparison
        </h3>
        <CompanyComparison companies={companies} period={selectedPeriod} />
      </div>
    </div>
  );
};

export default Dashboard;
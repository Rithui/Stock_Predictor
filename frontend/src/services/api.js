/**
 * API Service for Indian IT Stock Prediction App
 * Handles all backend communication
 */

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

/**
 * Generic fetch wrapper with error handling
 */
const apiFetch = async (url, options = {}) => {
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || `HTTP error! status: ${response.status}`);
    }

    return data;
  } catch (error) {
    console.error('API Error:', error);
    throw error;
  }
};

/**
 * Send natural language query to AI assistant
 */
export const sendQuery = async (query) => {
  return apiFetch(`${API_BASE_URL}/query`, {
    method: 'POST',
    body: JSON.stringify({ query }),
  });
};

/**
 * Get technical indicators for a company
 */
export const getTechnicalIndicators = async (symbol) => {
  const cleanSymbol = symbol.replace('.NS', '');
  return apiFetch(`${API_BASE_URL}/technical/${cleanSymbol}.NS`);
};

/**
 * Get list of all companies
 */
export const getCompanies = async () => {
  return apiFetch(`${API_BASE_URL}/companies`);
};

/**
 * Compare multiple companies
 */
export const compareCompanies = async (symbols = []) => {
  return apiFetch(`${API_BASE_URL}/compare`, {
    method: 'POST',
    body: JSON.stringify({ symbols }),
  });
};

/**
 * Get performance analysis
 */
export const getPerformance = async (days = 30) => {
  return apiFetch(`${API_BASE_URL}/performance?days=${days}`);
};

/**
 * Get buy/sell recommendation
 */
export const getRecommendation = async (symbol) => {
  const cleanSymbol = symbol.replace('.NS', '');
  return apiFetch(`${API_BASE_URL}/recommendation/${cleanSymbol}.NS`);
};

/**
 * Get current stock price
 */
export const getCurrentPrice = async (symbol) => {
  const cleanSymbol = symbol.replace('.NS', '');
  return apiFetch(`${API_BASE_URL}/stock/${cleanSymbol}.NS/current`);
};

/**
 * Get historical stock data
 */
export const getHistoricalData = async (symbol, days = 90) => {
  const cleanSymbol = symbol.replace('.NS', '');
  return apiFetch(`${API_BASE_URL}/stock/${cleanSymbol}.NS/historical?days=${days}`);
};

/**
 * Health check
 */
export const checkHealth = async () => {
  return apiFetch(`${API_BASE_URL}/health`);
};

/**
 * Get prediction for a stock
 */
export const getPrediction = async (symbol, days = 30) => {
  const cleanSymbol = symbol.replace('.NS', '');
  return apiFetch(`${API_BASE_URL}/predict/${cleanSymbol}.NS`, {
    method: 'POST',
    body: JSON.stringify({ days }),
  });
};

// Export all as default
export default {
  sendQuery,
  getTechnicalIndicators,
  getCompanies,
  compareCompanies,
  getPerformance,
  getRecommendation,
  getCurrentPrice,
  getHistoricalData,
  checkHealth,
  getPrediction,
};
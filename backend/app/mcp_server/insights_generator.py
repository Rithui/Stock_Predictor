"""
AI-powered insights generator for stock predictions
Handles natural language queries and generates insights
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import re

class InsightsGenerator:
    def __init__(self, data_file=None):
        if data_file is None:
            data_file = Path(__file__).parent.parent.parent / 'data' / 'indian_it_sector_historical_data.csv'
        
        self.data_file = data_file
        self.data = None
        self.load_data()
        
        # Company name mapping
        self.company_mapping = {
            'wipro': 'WIPRO.NS',
            'infosys': 'INFY.NS',
            'tech mahindra': 'TECHM.NS',
            'techm': 'TECHM.NS',
            'tcs': 'TCS.NS',
            'tata consultancy': 'TCS.NS',
            'hcl': 'HCLTECH.NS',
            'hcl technologies': 'HCLTECH.NS',
            'hcl tech': 'HCLTECH.NS'
        }
        
    def load_data(self):
        """Load stock data"""
        try:
            if self.data_file.exists():
                self.data = pd.read_csv(self.data_file)
                self.data['Date'] = pd.to_datetime(self.data['Date'])
                return True
            else:
                print(f"Data file not found: {self.data_file}")
                return False
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def parse_query(self, query):
        """Parse natural language query and extract intent and entities"""
        query_lower = query.lower()
        
        # Detect intent
        intent = None
        company = None
        days = None
        compare_companies = []
        
        # Intent detection
        if any(word in query_lower for word in ['predict', 'prediction', 'forecast']):
            intent = 'predict'
        elif any(word in query_lower for word in ['compare', 'comparison', 'vs', 'versus']):
            intent = 'compare'
        elif any(word in query_lower for word in ['technical', 'indicator', 'rsi', 'macd', 'moving average', 'ma']):
            intent = 'technical'
        elif any(word in query_lower for word in ['buy', 'sell', 'invest', 'investment']):
            intent = 'recommendation'
        elif any(word in query_lower for word in ['best', 'top', 'performed', 'performance']):
            intent = 'performance'
        elif any(word in query_lower for word in ['trend', 'trending', 'momentum']):
            intent = 'trend'
        else:
            intent = 'general'
        
        # Extract company names
        for name, symbol in self.company_mapping.items():
            if name in query_lower:
                if intent == 'compare':
                    compare_companies.append(symbol)
                else:
                    company = symbol
                    break
        
        # Extract time period
        days_match = re.search(r'(\d+)\s*(day|week|month)', query_lower)
        if days_match:
            number = int(days_match.group(1))
            unit = days_match.group(2)
            if unit == 'week':
                days = number * 7
            elif unit == 'month':
                days = number * 30
            else:
                days = number
        else:
            days = 30  # Default
        
        return {
            'intent': intent,
            'company': company,
            'days': days,
            'compare_companies': compare_companies,
            'original_query': query
        }
    
    def process_query(self, query):
        """Process query and generate response"""
        parsed = self.parse_query(query)
        
        if parsed['intent'] == 'technical':
            return self.get_technical_indicators(parsed['company'])
        elif parsed['intent'] == 'predict':
            return self.generate_prediction_insights(parsed['company'], parsed['days'])
        elif parsed['intent'] == 'compare':
            if len(parsed['compare_companies']) >= 2:
                return self.compare_companies(parsed['compare_companies'])
            else:
                return self.compare_all_companies()
        elif parsed['intent'] == 'recommendation':
            return self.get_recommendation(parsed['company'])
        elif parsed['intent'] == 'performance':
            return self.get_performance_analysis(parsed['days'])
        elif parsed['intent'] == 'trend':
            return self.get_trend_analysis(parsed['company'])
        else:
            return {
                'error': 'Query not understood',
                'suggestion': 'Try: "Predict TCS for next week" or "Compare Infosys and Wipro"'
            }
    
    def get_technical_indicators(self, symbol):
        """Get technical indicators for a company"""
        if symbol is None:
            return {'error': 'Company not specified. Please mention a company name.'}
        
        if self.data is None:
            return {'error': 'No data available'}
        
        # Get latest data for the symbol
        symbol_data = self.data[self.data['Symbol'] == symbol].sort_values('Date')
        
        if symbol_data.empty:
            return {'error': f'No data found for {symbol}'}
        
        latest = symbol_data.iloc[-1]
        
        # Company name
        company_names = {
            'WIPRO.NS': 'Wipro',
            'INFY.NS': 'Infosys',
            'TECHM.NS': 'Tech Mahindra',
            'TCS.NS': 'TCS',
            'HCLTECH.NS': 'HCL Technologies'
        }
        company_name = company_names.get(symbol, symbol)
        
        # Prepare technical indicators
        indicators = {
            'company': company_name,
            'symbol': symbol,
            'date': latest['Date'].strftime('%Y-%m-%d'),
            'current_price': float(latest['Close']),
            'moving_averages': {
                'ma_5': float(latest.get('MA_5', 0)) if pd.notna(latest.get('MA_5')) else None,
                'ma_10': float(latest.get('MA_10', 0)) if pd.notna(latest.get('MA_10')) else None,
                'ma_20': float(latest.get('MA_20', 0)) if pd.notna(latest.get('MA_20')) else None,
                'ma_50': float(latest.get('MA_50', 0)) if pd.notna(latest.get('MA_50')) else None,
            },
            'exponential_moving_averages': {
                'ema_12': float(latest.get('EMA_12', 0)) if pd.notna(latest.get('EMA_12')) else None,
                'ema_26': float(latest.get('EMA_26', 0)) if pd.notna(latest.get('EMA_26')) else None,
            },
            'oscillators': {
                'rsi': float(latest.get('RSI', 0)) if pd.notna(latest.get('RSI')) else None,
                'macd': float(latest.get('MACD', 0)) if pd.notna(latest.get('MACD')) else None,
                'signal_line': float(latest.get('Signal_Line', 0)) if pd.notna(latest.get('Signal_Line')) else None,
            },
            'bollinger_bands': {
                'upper': float(latest.get('Bollinger_Upper', 0)) if pd.notna(latest.get('Bollinger_Upper')) else None,
                'middle': float(latest.get('Bollinger_Middle', 0)) if pd.notna(latest.get('Bollinger_Middle')) else None,
                'lower': float(latest.get('Bollinger_Lower', 0)) if pd.notna(latest.get('Bollinger_Lower')) else None,
            },
            'volatility': {
                'value': float(latest.get('Volatility', 0)) if pd.notna(latest.get('Volatility')) else None,
                'atr': float(latest.get('ATR', 0)) if pd.notna(latest.get('ATR')) else None,
            },
            'daily_return': float(latest.get('Daily_Return', 0)) if pd.notna(latest.get('Daily_Return')) else None
        }
        
        # Generate insights
        insights = []
        
        # RSI analysis
        rsi = indicators['oscillators']['rsi']
        if rsi:
            if rsi > 70:
                insights.append(f"RSI is {rsi:.2f} - Stock is in OVERBOUGHT territory. Consider taking profits.")
            elif rsi < 30:
                insights.append(f"RSI is {rsi:.2f} - Stock is in OVERSOLD territory. Potential buying opportunity.")
            else:
                insights.append(f"RSI is {rsi:.2f} - Stock is in NEUTRAL zone.")
        
        # Moving average analysis
        price = indicators['current_price']
        ma_20 = indicators['moving_averages']['ma_20']
        ma_50 = indicators['moving_averages']['ma_50']
        
        if ma_20 and ma_50:
            if price > ma_20 > ma_50:
                insights.append("Strong UPTREND - Price above MA(20) and MA(50).")
            elif price < ma_20 < ma_50:
                insights.append("Strong DOWNTREND - Price below MA(20) and MA(50).")
            elif price > ma_20:
                insights.append("BULLISH signal - Price above MA(20).")
            else:
                insights.append("BEARISH signal - Price below MA(20).")
        
        # MACD analysis
        macd = indicators['oscillators']['macd']
        signal = indicators['oscillators']['signal_line']
        
        if macd and signal:
            if macd > signal:
                insights.append("MACD is BULLISH - MACD above signal line.")
            else:
                insights.append("MACD is BEARISH - MACD below signal line.")
        
        # Bollinger Bands analysis
        bb_upper = indicators['bollinger_bands']['upper']
        bb_lower = indicators['bollinger_bands']['lower']
        
        if bb_upper and bb_lower:
            if price > bb_upper:
                insights.append("Price above Bollinger Upper Band - Possible OVERBOUGHT condition.")
            elif price < bb_lower:
                insights.append("Price below Bollinger Lower Band - Possible OVERSOLD condition.")
        
        indicators['insights'] = insights
        
        return indicators
    
    def generate_prediction_insights(self, symbol, days):
        """Generate prediction insights"""
        if symbol is None:
            return {'error': 'Company not specified'}
        
        return {
            'company': symbol,
            'prediction_days': days,
            'message': f'Prediction for {symbol} for next {days} days',
            'note': 'Use the /predict endpoint with ML model for actual predictions'
        }
    
    def compare_companies(self, symbols):
        """Compare multiple companies"""
        if self.data is None:
            return {'error': 'No data available'}
        
        comparison = []
        
        for symbol in symbols:
            symbol_data = self.data[self.data['Symbol'] == symbol].sort_values('Date')
            if not symbol_data.empty:
                latest = symbol_data.iloc[-1]
                comparison.append({
                    'symbol': symbol,
                    'close': float(latest['Close']),
                    'rsi': float(latest.get('RSI', 0)) if pd.notna(latest.get('RSI')) else None,
                    'daily_return': float(latest.get('Daily_Return', 0)) if pd.notna(latest.get('Daily_Return')) else None
                })
        
        return {'comparison': comparison}
    
    def compare_all_companies(self):
        """Compare all companies"""
        if self.data is None:
            return {'error': 'No data available'}
        
        symbols = self.data['Symbol'].unique()
        return self.compare_companies(symbols)
    
    def get_recommendation(self, symbol):
        """Get buy/sell recommendation"""
        indicators = self.get_technical_indicators(symbol)
        
        if 'error' in indicators:
            return indicators
        
        # Simple recommendation logic
        score = 0
        
        rsi = indicators['oscillators']['rsi']
        if rsi:
            if rsi < 30:
                score += 2
            elif rsi > 70:
                score -= 2
        
        price = indicators['current_price']
        ma_20 = indicators['moving_averages']['ma_20']
        
        if ma_20 and price > ma_20:
            score += 1
        elif ma_20 and price < ma_20:
            score -= 1
        
        if score >= 2:
            recommendation = 'BUY'
        elif score <= -2:
            recommendation = 'SELL'
        else:
            recommendation = 'HOLD'
        
        return {
            'company': indicators['company'],
            'recommendation': recommendation,
            'score': score,
            'current_price': price,
            'indicators': indicators
        }
    
    def get_performance_analysis(self, days):
        """Get performance analysis for all companies"""
        if self.data is None:
            return {'error': 'No data available'}
        
        end_date = self.data['Date'].max()
        start_date = end_date - timedelta(days=days)
        
        performance = []
        
        for symbol in self.data['Symbol'].unique():
            symbol_data = self.data[
                (self.data['Symbol'] == symbol) & 
                (self.data['Date'] >= start_date)
            ].sort_values('Date')
            
            if len(symbol_data) > 1:
                start_price = symbol_data.iloc[0]['Close']
                end_price = symbol_data.iloc[-1]['Close']
                change_pct = ((end_price - start_price) / start_price) * 100
                
                performance.append({
                    'symbol': symbol,
                    'start_price': float(start_price),
                    'end_price': float(end_price),
                    'change_percent': float(change_pct)
                })
        
        # Sort by performance
        performance.sort(key=lambda x: x['change_percent'], reverse=True)
        
        return {
            'period_days': days,
            'performance': performance,
            'best_performer': performance[0] if performance else None,
            'worst_performer': performance[-1] if performance else None
        }
    
    def get_trend_analysis(self, symbol):
        """Get trend analysis"""
        if symbol is None:
            return {'error': 'Company not specified'}
        
        indicators = self.get_technical_indicators(symbol)
        
        if 'error' in indicators:
            return indicators
        
        # Determine trend
        price = indicators['current_price']
        ma_5 = indicators['moving_averages']['ma_5']
        ma_20 = indicators['moving_averages']['ma_20']
        ma_50 = indicators['moving_averages']['ma_50']
        
        if ma_5 and ma_20 and ma_50:
            if price > ma_5 > ma_20 > ma_50:
                trend = 'Strong Uptrend'
                strength = 'Strong'
            elif price > ma_20:
                trend = 'Uptrend'
                strength = 'Moderate'
            elif price < ma_5 < ma_20 < ma_50:
                trend = 'Strong Downtrend'
                strength = 'Strong'
            elif price < ma_20:
                trend = 'Downtrend'
                strength = 'Moderate'
            else:
                trend = 'Sideways'
                strength = 'Weak'
        else:
            trend = 'Unknown'
            strength = 'N/A'
        
        return {
            'company': indicators['company'],
            'trend': trend,
            'strength': strength,
            'current_price': price,
            'moving_averages': indicators['moving_averages'],
            'rsi': indicators['oscillators']['rsi']
        }
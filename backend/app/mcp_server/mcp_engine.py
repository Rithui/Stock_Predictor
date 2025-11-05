from typing import Dict, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from ..models.predictor import StockPredictor
from .insights_generator import InsightsGenerator

logger = logging.getLogger(__name__)

class MCPEngine:
    """Multi-Company Predictor Engine - Core AI system"""
    
    def __init__(self):
        self.predictor = StockPredictor()
        self.insights_generator = InsightsGenerator()
        self.companies = ['TCS', 'Infosys', 'Wipro', 'HCL Technologies', 'Tech Mahindra']
        self.model_versions = {}
        self.performance_metrics = {}
        
    def predict_company(self, company: str, days: int = 30) -> Dict:
        """Dynamic company-based prediction"""
        if company not in self.companies:
            raise ValueError(f"Company {company} not supported")
        
        # Get predictions
        predictions = self.predictor.predict_future(company, days)
        
        # Get investment signal
        signal = self.predictor.get_investment_signal(company)
        
        # Generate insights
        insights = self.insights_generator.generate_insights(company, predictions, signal)
        
        return {
            'company': company,
            'predictions': predictions,
            'signal': signal,
            'insights': insights,
            'timestamp': datetime.now().isoformat()
        }
    
    def compare_companies(self, company1: str, company2: str) -> Dict:
        """Compare two companies"""
        # Get data for both companies
        data1 = self.predict_company(company1, days=30)
        data2 = self.predict_company(company2, days=30)
        
        # Compare metrics
        comparison = {
            'companies': [company1, company2],
            'current_prices': [
                data1['signal']['current_price'],
                data2['signal']['current_price']
            ],
            'predicted_changes': [
                data1['predictions']['predicted_change'],
                data2['predictions']['predicted_change']
            ],
            'signals': [
                data1['signal']['signal'],
                data2['signal']['signal']
            ],
            'rsi_values': [
                data1['signal']['metrics']['rsi'],
                data2['signal']['metrics']['rsi']
            ],
            'volatility': [
                data1['signal']['metrics']['volatility'],
                data2['signal']['metrics']['volatility']
            ],
            'recommendation': self._get_comparison_recommendation(data1, data2),
            'analysis': self.insights_generator.generate_comparison_analysis(
                company1, company2, data1, data2
            )
        }
        
        return comparison
    
    def _get_comparison_recommendation(self, data1: Dict, data2: Dict) -> Dict:
        """Generate comparison-based recommendation"""
        score1 = self._calculate_investment_score(data1)
        score2 = self._calculate_investment_score(data2)
        
        if score1 > score2:
            preferred = data1['company']
            reason = f"Better growth potential ({data1['predictions']['predicted_change']:.2f}%) and stronger signals"
        else:
            preferred = data2['company']
            reason = f"Better growth potential ({data2['predictions']['predicted_change']:.2f}%) and stronger signals"
        
        return {
            'preferred_stock': preferred,
            'reason': reason,
            'score_difference': abs(score1 - score2)
        }
    
    def _calculate_investment_score(self, data: Dict) -> float:
        """Calculate investment score for a company"""
        score = 50  # Base score
        
        # Price trend score
        change = data['predictions']['predicted_change']
        score += min(max(change * 2, -30), 30)
        
        # Signal confidence score
        if data['signal']['signal'] == 'BUY':
            score += data['signal']['confidence'] * 0.3
        elif data['signal']['signal'] == 'SELL':
            score -= data['signal']['confidence'] * 0.3
        
        # RSI score
        rsi = data['signal']['metrics']['rsi']
        if 40 <= rsi <= 60:
            score += 10
        elif rsi < 30 or rsi > 70:
            score -= 10
        
        # Volatility penalty
        volatility = data['signal']['metrics']['volatility']
        score -= min(volatility * 100, 20)
        
        return max(0, min(100, score))
    
    def get_portfolio_recommendations(self, budget: float = 100000) -> Dict:
        """Generate portfolio recommendations based on budget"""
        recommendations = []
        
        for company in self.companies:
            data = self.predict_company(company, days=30)
            score = self._calculate_investment_score(data)
            
            recommendations.append({
                'company': company,
                'score': score,
                'signal': data['signal']['signal'],
                'current_price': data['signal']['current_price'],
                'predicted_change': data['predictions']['predicted_change']
            })
        
        # Sort by score
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        # Allocate budget
        total_score = sum(r['score'] for r in recommendations if r['signal'] != 'SELL')
        
        portfolio = []
        for rec in recommendations:
            if rec['signal'] != 'SELL' and total_score > 0:
                allocation = (rec['score'] / total_score) * budget
                shares = int(allocation / rec['current_price'])
                if shares > 0:
                    portfolio.append({
                        'company': rec['company'],
                        'allocation': allocation,
                        'shares': shares,
                        'current_price': rec['current_price'],
                        'predicted_return': allocation * (rec['predicted_change'] / 100)
                    })
        
        total_predicted_return = sum(p['predicted_return'] for p in portfolio)
        
        return {
            'budget': budget,
            'portfolio': portfolio,
            'total_predicted_return': total_predicted_return,
            'return_percentage': (total_predicted_return / budget) * 100,
            'recommendations': recommendations[:3]  # Top 3 recommendations
        }
    
    def process_natural_query(self, query: str) -> Dict:
        """Process natural language queries"""
        query_lower = query.lower()
        
        # Extract company names
        company = None
        for c in self.companies:
            if c.lower() in query_lower:
                company = c
                break
        
        # Determine query type
        if 'forecast' in query_lower or 'predict' in query_lower:
            days = 10  # Default
            if 'month' in query_lower:
                days = 30
            elif 'week' in query_lower:
                days = 7
            
            if company:
                return self.predict_company(company, days)
            else:
                return {'error': 'Please specify a company for prediction'}
        
        elif 'compare' in query_lower:
            # Extract two companies from query
            found_companies = [c for c in self.companies if c.lower() in query_lower]
            if len(found_companies) >= 2:
                return self.compare_companies(found_companies[0], found_companies[1])
            else:
                return {'error': 'Please specify two companies for comparison'}
        
        elif 'best' in query_lower or 'top' in query_lower:
            portfolio = self.get_portfolio_recommendations()
            return {
                'query': query,
                'response': f"Top performing stock: {portfolio['recommendations'][0]['company']}",
                'details': portfolio['recommendations']
            }
        
        else:
            return {
                'error': 'Query not understood',
                'suggestion': 'Try: "Predict TCS for next week" or "Compare Infosys and Wipro"'
            }
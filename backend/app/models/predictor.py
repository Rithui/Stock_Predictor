import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
from .data_processor import DataProcessor
from .lstm_model import StockLSTMModel
from sklearn.model_selection import train_test_split
import logging

logger = logging.getLogger(__name__)

class StockPredictor:
    def __init__(self):
        self.data_processor = DataProcessor()
        self.models = {}
        self.predictions_cache = {}
        
    def train_company_model(self, company: str) -> Dict:
        """Train model for a specific company"""
        logger.info(f"Training model for {company}")
        
        # Get company data
        df = self.data_processor.get_company_data(company)
        
        # Prepare LSTM data
        X, y = self.data_processor.prepare_lstm_data(df)
        
        # Split data
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # Train model
        lstm_model = StockLSTMModel(lookback=60, features=X.shape[2])
        history = lstm_model.train(X_train, y_train, X_val, y_val, company)
        
        self.models[company] = lstm_model
        
        return {
            'company': company,
            'train_loss': float(history['loss'][-1]),
            'val_loss': float(history['val_loss'][-1]),
            'model_status': 'trained'
        }
    
    def predict_future(self, company: str, days: int = 30) -> Dict:
        """Predict future stock prices"""
        # Load or train model
        if company not in self.models:
            lstm_model = StockLSTMModel()
            if not lstm_model.load_model(company):
                self.train_company_model(company)
            else:
                self.models[company] = lstm_model
        
        # Get company data
        df = self.data_processor.get_company_data(company)
        X, _ = self.data_processor.prepare_lstm_data(df)
        
        # Get last sequence
        last_sequence = X[-1:].copy()
        predictions = []
        
        # Predict future prices
        for _ in range(days):
            pred = self.models[company].predict(last_sequence)
            predictions.append(float(pred[0, 0]))
            
            # Update sequence for next prediction
            new_sequence = np.roll(last_sequence[0], -1, axis=0)
            new_sequence[-1, 3] = pred[0, 0]  # Update Close price
            last_sequence = new_sequence.reshape(1, *new_sequence.shape)
        
        # Inverse transform predictions
        dummy_features = np.zeros((len(predictions), 10))
        dummy_features[:, 3] = predictions
        actual_prices = self.data_processor.scaler.inverse_transform(dummy_features)[:, 3]
        
        # Generate dates
        last_date = df['Date'].iloc[-1]
        future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=days)
        
        return {
            'company': company,
            'predictions': [
                {
                    'date': date.strftime('%Y-%m-%d'),
                    'predicted_price': float(price)
                }
                for date, price in zip(future_dates, actual_prices)
            ],
            'current_price': float(df['Close'].iloc[-1]),
            'predicted_change': float((actual_prices[-1] - df['Close'].iloc[-1]) / df['Close'].iloc[-1] * 100)
        }
    
    def get_investment_signal(self, company: str) -> Dict:
        """Generate investment signal based on predictions and indicators"""
        # Get predictions
        predictions = self.predict_future(company, days=7)
        
        # Get current metrics
        metrics = self.data_processor.get_latest_metrics(company)
        
        # Calculate signals
        price_trend = predictions['predicted_change']
        rsi = metrics['rsi']
        current_price = metrics['current_price']
        support = metrics['support']
        resistance = metrics['resistance']
        
        # Signal logic
        signal = 'HOLD'
        confidence = 50
        reasons = []
        
        # Price trend analysis
        if price_trend > 5:
            signal = 'BUY'
            confidence += 20
            reasons.append(f"Expected {price_trend:.2f}% gain in 7 days")
        elif price_trend < -5:
            signal = 'SELL'
            confidence += 20
            reasons.append(f"Expected {price_trend:.2f}% loss in 7 days")
        
        # RSI analysis
        if rsi < 30:
            if signal != 'SELL':
                signal = 'BUY'
            confidence += 15
            reasons.append(f"RSI oversold at {rsi:.2f}")
        elif rsi > 70:
            if signal != 'BUY':
                signal = 'SELL'
            confidence += 15
            reasons.append(f"RSI overbought at {rsi:.2f}")
        
        # Support/Resistance analysis
        if current_price <= support * 1.02:
            if signal != 'SELL':
                signal = 'BUY'
            confidence += 10
            reasons.append(f"Near support level ₹{support:.2f}")
        elif current_price >= resistance * 0.98:
            if signal != 'BUY':
                signal = 'SELL'
            confidence += 10
            reasons.append(f"Near resistance level ₹{resistance:.2f}")
        
        # MA analysis
        if current_price > metrics['ma_7'] > metrics['ma_21']:
            confidence += 10
            if signal == 'BUY':
                reasons.append("Bullish MA crossover")
        elif current_price < metrics['ma_7'] < metrics['ma_21']:
            confidence += 10
            if signal == 'SELL':
                reasons.append("Bearish MA crossover")
        
        confidence = min(confidence, 95)
        
        return {
            'company': company,
            'signal': signal,
            'confidence': confidence,
            'reasons': reasons,
            'current_price': current_price,
            'target_price': predictions['predictions'][-1]['predicted_price'],
            'stop_loss': support * 0.98 if signal == 'BUY' else resistance * 1.02,
            'metrics': metrics
        }
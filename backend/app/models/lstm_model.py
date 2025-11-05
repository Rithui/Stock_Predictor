import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
import os
import logging

logger = logging.getLogger(__name__)

class StockLSTMModel:
    def __init__(self, lookback: int = 60, features: int = 10):
        self.lookback = lookback
        self.features = features
        self.model = None
        self.model_path = "models/saved/"
        os.makedirs(self.model_path, exist_ok=True)
    
    def build_model(self) -> Sequential:
        """Build LSTM model architecture"""
        model = Sequential([
            LSTM(128, return_sequences=True, input_shape=(self.lookback, self.features)),
            Dropout(0.2),
            BatchNormalization(),
            
            LSTM(64, return_sequences=True),
            Dropout(0.2),
            BatchNormalization(),
            
            LSTM(32, return_sequences=False),
            Dropout(0.2),
            BatchNormalization(),
            
            Dense(16, activation='relu'),
            Dropout(0.1),
            Dense(1)
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_val: np.ndarray, y_val: np.ndarray, 
              company: str, epochs: int = 100) -> dict:
        """Train the LSTM model"""
        self.model = self.build_model()
        
        # Callbacks
        early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=0.00001)
        
        # Train model
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=32,
            callbacks=[early_stop, reduce_lr],
            verbose=1
        )
        
        # Save model
        model_file = os.path.join(self.model_path, f"{company}_lstm_model.h5")
        self.model.save(model_file)
        logger.info(f"Model saved for {company} at {model_file}")
        
        return history.history
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions"""
        if self.model is None:
            raise ValueError("Model not trained or loaded")
        return self.model.predict(X)
    
    def load_model(self, company: str) -> bool:
        """Load a saved model"""
        model_file = os.path.join(self.model_path, f"{company}_lstm_model.h5")
        if os.path.exists(model_file):
            self.model = load_model(model_file)
            logger.info(f"Model loaded for {company}")
            return True
        return False
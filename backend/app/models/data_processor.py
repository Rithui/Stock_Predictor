# backend/app/models/data_processor.py

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from typing import Tuple, Dict, List
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self, data_path: str = "data/indian_it_sector_historical_data.csv"):
        self.data_path = data_path
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.data = None
        self.companies = ['TCS', 'Infosys', 'Wipro', 'HCL Technologies', 'Tech Mahindra']
        
        # Symbol to company name mapping
        # Maps base symbol (without .NS/.BO suffix) to full company name
        self.symbol_to_company = {
            'TCS': 'TCS',
            'INFY': 'Infosys',
            'WIPRO': 'Wipro',
            'HCLTECH': 'HCL Technologies',
            'TECHM': 'Tech Mahindra',
            # Add more mappings as needed
        }
    
    def extract_company_from_symbol(self, symbol: str) -> str:
        """
        Extract company name from stock symbol
        Examples: 'TCS.NS' -> 'TCS', 'INFY.BO' -> 'Infosys'
        """
        if pd.isna(symbol):
            return None
        
        # Remove common exchange suffixes
        base_symbol = str(symbol).replace('.NS', '').replace('.BO', '').replace('.BSE', '').strip()
        
        # Map to full company name, or return base symbol if not in mapping
        company_name = self.symbol_to_company.get(base_symbol, base_symbol)
        
        return company_name
    
    def load_data(self) -> pd.DataFrame:
        """Load and preprocess the dataset"""
        try:
            # Check if file exists
            if not os.path.exists(self.data_path):
                raise FileNotFoundError(
                    f"Data file not found: {self.data_path}\n"
                    f"Current directory: {os.getcwd()}\n"
                    f"Looking for file at: {os.path.abspath(self.data_path)}"
                )
            
            # Load CSV
            self.data = pd.read_csv(self.data_path)
            logger.info(f"CSV loaded with columns: {self.data.columns.tolist()}")
            
            # Handle Symbol column if Company column doesn't exist
            if 'Symbol' in self.data.columns and 'Company' not in self.data.columns:
                logger.info("Creating 'Company' column from 'Symbol' column")
                self.data['Company'] = self.data['Symbol'].apply(self.extract_company_from_symbol)
                
                # Log the mapping
                unique_mappings = self.data[['Symbol', 'Company']].drop_duplicates()
                logger.info("Symbol to Company mappings:")
                for _, row in unique_mappings.iterrows():
                    logger.info(f"  {row['Symbol']} → {row['Company']}")
            
            # Check for required columns
            required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Company']
            missing_columns = [col for col in required_columns if col not in self.data.columns]
            
            if missing_columns:
                raise ValueError(
                    f"Missing required columns: {missing_columns}\n"
                    f"Available columns: {self.data.columns.tolist()}"
                )
            
            # Convert Date to datetime and remove timezone info
            self.data['Date'] = pd.to_datetime(self.data['Date'])
            
            # Remove timezone if present
            if self.data['Date'].dt.tz is not None:
                self.data['Date'] = self.data['Date'].dt.tz_localize(None)
            
            # Handle Adj Close if missing
            if 'Adj Close' not in self.data.columns:
                logger.info("'Adj Close' column not found, using 'Close' as 'Adj Close'")
                self.data['Adj Close'] = self.data['Close']
            
            # Remove rows with null Company values
            null_company_count = self.data['Company'].isna().sum()
            if null_company_count > 0:
                logger.warning(f"Removing {null_company_count} rows with null Company values")
                self.data = self.data[self.data['Company'].notna()]
            
            # Sort data by Company and Date
            self.data = self.data.sort_values(['Company', 'Date'])
            
            # Remove duplicates
            original_len = len(self.data)
            self.data = self.data.drop_duplicates(subset=['Company', 'Date'], keep='last')
            duplicates_removed = original_len - len(self.data)
            if duplicates_removed > 0:
                logger.info(f"Removed {duplicates_removed} duplicate rows")
            
            # Log company information
            companies_in_data = self.data['Company'].unique()
            logger.info(f"Companies found in data: {companies_in_data.tolist()}")
            logger.info(f"Total records loaded: {len(self.data)}")
            
            # Log rows per company
            for company in companies_in_data:
                company_data = self.data[self.data['Company'] == company]
                date_range = f"{company_data['Date'].min().strftime('%Y-%m-%d')} to {company_data['Date'].max().strftime('%Y-%m-%d')}"
                logger.info(f"  {company}: {len(company_data)} rows ({date_range})")
            
            # Warn about insufficient data
            min_rows = self.data.groupby('Company').size().min()
            if min_rows < 60:
                logger.warning(
                    f"Minimum rows per company is {min_rows}. "
                    f"At least 60 rows recommended for LSTM predictions."
                )
            
            return self.data
            
        except FileNotFoundError as e:
            logger.error(str(e))
            raise
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to the dataframe"""
        df = df.copy()
        
        # Ensure data is sorted by date
        df = df.sort_values('Date')
        
        # Price-based features
        df['Returns'] = df['Close'].pct_change()
        df['Log_Returns'] = np.log(df['Close'] / df['Close'].shift(1))
        
        # Moving averages
        df['MA_7'] = df['Close'].rolling(window=7, min_periods=1).mean()
        df['MA_21'] = df['Close'].rolling(window=21, min_periods=1).mean()
        df['MA_50'] = df['Close'].rolling(window=50, min_periods=1).mean()
        df['MA_200'] = df['Close'].rolling(window=200, min_periods=1).mean()
        
        # Exponential moving averages
        df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
        df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()
        
        # MACD (Moving Average Convergence Divergence)
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
        
        # RSI (Relative Strength Index)
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # Fill initial RSI NaN values with 50 (neutral)
        df['RSI'] = df['RSI'].fillna(50)
        
        # Bollinger Bands
        df['BB_Middle'] = df['Close'].rolling(window=20).mean()
        bb_std = df['Close'].rolling(window=20).std()
        df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
        df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
        df['BB_Width'] = df['BB_Upper'] - df['BB_Lower']
        
        # Bollinger Band Position (0 to 1, where 0.5 is middle)
        df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Width'])
        df['BB_Position'] = df['BB_Position'].fillna(0.5)
        
        # Volume indicators
        df['Volume_MA'] = df['Volume'].rolling(window=20, min_periods=1).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_MA']
        df['Volume_Ratio'] = df['Volume_Ratio'].fillna(1)
        
        # Volatility (standard deviation of returns)
        df['Volatility'] = df['Returns'].rolling(window=20).std()
        df['Volatility'] = df['Volatility'].fillna(0)
        
        # Support and Resistance levels
        df['Support'] = df['Low'].rolling(window=20, min_periods=1).min()
        df['Resistance'] = df['High'].rolling(window=20, min_periods=1).max()
        
        # Price position relative to range
        df['Price_Range'] = df['Resistance'] - df['Support']
        df['Price_Position'] = (df['Close'] - df['Support']) / df['Price_Range']
        df['Price_Position'] = df['Price_Position'].fillna(0.5)
        
        return df
    
    def prepare_lstm_data(self, df: pd.DataFrame, lookback: int = 60) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM model"""
        # Select features for LSTM
        feature_cols = [
            'Open', 'High', 'Low', 'Close', 'Volume', 
            'MA_7', 'MA_21', 'RSI', 'MACD', 'BB_Position'
        ]
        
        # Remove NaN values
        df_clean = df.dropna(subset=feature_cols)
        
        # Check if we have enough data
        if len(df_clean) < lookback:
            raise ValueError(
                f"Insufficient data for LSTM. Need at least {lookback} rows, "
                f"but only have {len(df_clean)} rows after removing NaN values."
            )
        
        # Extract features
        features = df_clean[feature_cols].values
        
        # Scale the features
        scaled_features = self.scaler.fit_transform(features)
        
        # Create sequences for LSTM
        X, y = [], []
        for i in range(lookback, len(scaled_features)):
            X.append(scaled_features[i-lookback:i])
            y.append(scaled_features[i, 3])  # Index 3 is Close price
        
        return np.array(X), np.array(y)
    
    def get_company_data(self, company: str) -> pd.DataFrame:
        """Get data for a specific company"""
        if self.data is None:
            self.load_data()
        
        # Check if company exists in data
        available_companies = self.data['Company'].unique().tolist()
        
        if company not in available_companies:
            raise ValueError(
                f"Company '{company}' not found in data. "
                f"Available companies: {available_companies}"
            )
        
        # Filter data for the company
        company_data = self.data[self.data['Company'] == company].copy()
        
        # Add technical indicators
        company_data = self.add_technical_indicators(company_data)
        
        logger.info(f"Retrieved {len(company_data)} rows for {company}")
        
        return company_data
    
    def get_latest_metrics(self, company: str) -> Dict:
        """Get latest metrics for a company"""
        df = self.get_company_data(company)
        
        if len(df) == 0:
            raise ValueError(f"No data available for {company}")
        
        latest = df.iloc[-1]
        
        return {
            'current_price': float(latest['Close']),
            'volume': int(latest['Volume']),
            'rsi': float(latest['RSI']) if pd.notna(latest['RSI']) else 50.0,
            'macd': float(latest['MACD']) if pd.notna(latest['MACD']) else 0.0,
            'volatility': float(latest['Volatility']) if pd.notna(latest['Volatility']) else 0.0,
            'support': float(latest['Support']) if pd.notna(latest['Support']) else float(latest['Low']),
            'resistance': float(latest['Resistance']) if pd.notna(latest['Resistance']) else float(latest['High']),
            'ma_7': float(latest['MA_7']) if pd.notna(latest['MA_7']) else float(latest['Close']),
            'ma_21': float(latest['MA_21']) if pd.notna(latest['MA_21']) else float(latest['Close']),
        }
    
    def get_company_info(self, company: str) -> Dict:
        """Get company information from historical data"""
        try:
            if self.data is None:
                self.load_data()
            
            company_data = self.data[self.data['Company'] == company].copy()
            
            if len(company_data) == 0:
                raise ValueError(f"No data available for {company}")
            
            latest = company_data.iloc[-1]
            
            # Calculate 52-week high/low (or max available period)
            lookback_days = min(252, len(company_data))  # 252 trading days ≈ 1 year
            recent_data = company_data.tail(lookback_days)
            
            return {
                'name': company,
                'current_price': float(latest['Close']),
                'market_cap': 0,  # Not available in historical data
                'pe_ratio': 0,  # Not available in historical data
                'dividend_yield': 0,  # Not available in historical data
                '52_week_high': float(recent_data['High'].max()),
                '52_week_low': float(recent_data['Low'].min()),
                'volume': int(latest['Volume'])
            }
        except Exception as e:
            logger.error(f"Error getting info for {company}: {e}")
            return {
                'name': company,
                'current_price': 0,
                'market_cap': 0,
                'pe_ratio': 0,
                'dividend_yield': 0,
                '52_week_high': 0,
                '52_week_low': 0,
                'volume': 0
            }
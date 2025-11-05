"""
Daily data update script for Indian IT stocks - Model Training Version
Matches existing CSV structure for ML model
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf
import sys
from pathlib import Path
import logging
import pytz
import io

# Fix Windows console encoding
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# ============================================================================
# CONFIGURATION
# ============================================================================

# Base directory
BASE_DIR = Path(__file__).parent

# Data directories
DATA_DIR = BASE_DIR / 'data'
BACKUP_DIR = DATA_DIR / 'backup'
LOGS_DIR = BASE_DIR / 'logs'

# Create directories if they don't exist
for dir_path in [DATA_DIR, BACKUP_DIR, LOGS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# File paths
HISTORICAL_DATA_FILE = DATA_DIR / 'indian_it_sector_historical_data.csv'
LOG_FILE = LOGS_DIR / f'stock_app_{datetime.now().strftime("%Y%m%d")}.log'

# Exact column order from your existing CSV
REQUIRED_COLUMNS = [
    'Symbol', 'Volume', 'Low', 'Open', 'High', 'Close', 'Date',
    'MA_5', 'MA_10', 'MA_20', 'MA_50',
    'EMA_12', 'EMA_26',
    'Volatility', 'Daily_Return', 'RSI',
    'MACD', 'Signal_Line',
    'Bollinger_Upper', 'Bollinger_Lower', 'ATR',
    'Bollinger_Middle', 'Bollinger_Std'
]

# Indian IT Companies - NSE symbols
INDIAN_IT_STOCKS = {
    'WIPRO.NS': 'Wipro Limited',
    'INFY.NS': 'Infosys Limited',
    'TECHM.NS': 'Tech Mahindra Limited',
    'TCS.NS': 'Tata Consultancy Services',
    'HCLTECH.NS': 'HCL Technologies Limited'
}

# Get list of symbols
SYMBOLS = list(INDIAN_IT_STOCKS.keys())

# Settings
TIMEZONE = 'Asia/Kolkata'
HISTORICAL_DAYS = 730  # 2 years
DATA_UPDATE_TIME = "16:00"  # 4:00 PM IST

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8', errors='replace'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_indian_timezone_now():
    """Get current time in Indian timezone"""
    ist = pytz.timezone(TIMEZONE)
    return datetime.now(ist)

def standardize_timezone(df, date_column='Date'):
    """Standardize all timestamps to be timezone-naive"""
    if date_column in df.columns:
        df[date_column] = pd.to_datetime(df[date_column])
        if df[date_column].dt.tz is not None:
            df[date_column] = df[date_column].dt.tz_localize(None)
    return df

# ============================================================================
# MAIN UPDATE FUNCTION
# ============================================================================

def update_stock_data_daily():
    """
    Update stock data with the latest daily information for Indian IT companies
    """
    try:
        logger.info("="*70)
        logger.info("INDIAN IT STOCK DATA UPDATE - DAILY AUTOMATION")
        logger.info("="*70)
        
        current_time = get_indian_timezone_now()
        logger.info(f"Update started at: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        # Load existing data
        existing_df = None
        
        if HISTORICAL_DATA_FILE.exists():
            logger.info(f"Loading existing data from: {HISTORICAL_DATA_FILE}")
            existing_df = pd.read_csv(HISTORICAL_DATA_FILE)
            existing_df['Date'] = pd.to_datetime(existing_df['Date'])
            existing_df = standardize_timezone(existing_df, 'Date')
            
            # Create backup
            backup_file = BACKUP_DIR / f'backup_{current_time.strftime("%Y%m%d_%H%M%S")}.csv'
            existing_df.to_csv(backup_file, index=False)
            logger.info(f"Backup created: {backup_file.name}")
            
            latest_date = existing_df['Date'].max()
            logger.info(f"Latest date in existing data: {latest_date.strftime('%Y-%m-%d')}")
            logger.info(f"Existing records: {len(existing_df)}")
        else:
            latest_date = datetime.now() - timedelta(days=HISTORICAL_DAYS)
            logger.info(f"No existing data. Fetching {HISTORICAL_DAYS} days of history")
        
        # Calculate date range
        start_date = latest_date + timedelta(days=1)
        end_date = datetime.now()
        
        if start_date >= end_date:
            logger.info("Data is already up to date!")
            if existing_df is not None:
                generate_update_summary(existing_df, None, [])
            return True
        
        logger.info(f"Fetching data: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        logger.info("-"*70)
        
        # Fetch new data
        new_data_frames = []
        success_count = 0
        failed_symbols = []
        
        for symbol in SYMBOLS:
            try:
                company_name = INDIAN_IT_STOCKS[symbol]
                logger.info(f"Fetching: {company_name} ({symbol})")
                
                ticker = yf.Ticker(symbol)
                new_data = ticker.history(start=start_date, end=end_date)
                
                if new_data.empty:
                    logger.warning(f"  No new data for {symbol}")
                    continue
                
                # Process data
                new_data = new_data.reset_index()
                new_data = standardize_timezone(new_data, 'Date')
                
                # Add symbol
                new_data['Symbol'] = symbol
                
                # Keep only price/volume columns
                price_columns = ['Date', 'Symbol', 'Open', 'High', 'Low', 'Close', 'Volume']
                new_data = new_data[price_columns]
                
                new_data_frames.append(new_data)
                success_count += 1
                logger.info(f"  SUCCESS: {len(new_data)} records fetched")
                
            except Exception as e:
                logger.error(f"  ERROR: {str(e)}")
                failed_symbols.append(symbol)
                continue
        
        logger.info("-"*70)
        logger.info(f"Fetch Summary: {success_count} successful, {len(failed_symbols)} failed")
        
        # Combine and process data
        if new_data_frames:
            new_combined_df = pd.concat(new_data_frames, ignore_index=True)
            new_combined_df = standardize_timezone(new_combined_df, 'Date')
            
            logger.info(f"Total new records: {len(new_combined_df)}")
            
            # Merge with existing data
            if existing_df is not None:
                # Combine old and new data
                combined_df = pd.concat([existing_df, new_combined_df], ignore_index=True)
                
                # Remove duplicates
                combined_df = combined_df.drop_duplicates(subset=['Date', 'Symbol'], keep='last')
            else:
                combined_df = new_combined_df
            
            # Sort data
            combined_df = standardize_timezone(combined_df, 'Date')
            combined_df['Date'] = pd.to_datetime(combined_df['Date']).dt.tz_localize(None)
            combined_df = combined_df.sort_values(by=['Symbol', 'Date'], ignore_index=True)
            
            # Calculate technical indicators
            logger.info("Calculating technical indicators...")
            combined_df = calculate_technical_indicators(combined_df)
            
            # Ensure exact column order from original CSV
            combined_df = combined_df[REQUIRED_COLUMNS]
            
            # Save to file
            combined_df.to_csv(HISTORICAL_DATA_FILE, index=False)
            
            logger.info(f"Data saved to: {HISTORICAL_DATA_FILE.name}")
            logger.info(f"Total records in database: {len(combined_df)}")
            
            # Generate summary
            generate_update_summary(combined_df, new_combined_df, failed_symbols)
            
            return True
        else:
            logger.warning("No new data fetched!")
            if failed_symbols:
                logger.error(f"Failed symbols: {', '.join(failed_symbols)}")
            
            if existing_df is not None:
                generate_update_summary(existing_df, None, failed_symbols)
            
            return len(failed_symbols) == 0
            
    except Exception as e:
        logger.error(f"CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

# ============================================================================
# TECHNICAL INDICATORS
# ============================================================================

def calculate_technical_indicators(df):
    """Calculate all technical indicators matching the CSV structure"""
    try:
        # Initialize all indicator columns
        indicators = ['MA_5', 'MA_10', 'MA_20', 'MA_50', 'EMA_12', 'EMA_26',
                     'Volatility', 'Daily_Return', 'RSI', 'MACD', 'Signal_Line',
                     'Bollinger_Upper', 'Bollinger_Lower', 'Bollinger_Middle', 
                     'Bollinger_Std', 'ATR']
        
        for col in indicators:
            if col not in df.columns:
                df[col] = np.nan
        
        # Calculate for each symbol separately
        for symbol in df['Symbol'].unique():
            mask = df['Symbol'] == symbol
            symbol_data = df.loc[mask].copy().sort_values('Date')
            
            # Simple Moving Averages
            symbol_data['MA_5'] = symbol_data['Close'].rolling(window=5, min_periods=1).mean()
            symbol_data['MA_10'] = symbol_data['Close'].rolling(window=10, min_periods=1).mean()
            symbol_data['MA_20'] = symbol_data['Close'].rolling(window=20, min_periods=1).mean()
            symbol_data['MA_50'] = symbol_data['Close'].rolling(window=50, min_periods=1).mean()
            
            # Exponential Moving Averages
            symbol_data['EMA_12'] = symbol_data['Close'].ewm(span=12, adjust=False).mean()
            symbol_data['EMA_26'] = symbol_data['Close'].ewm(span=26, adjust=False).mean()
            
            # MACD
            symbol_data['MACD'] = symbol_data['EMA_12'] - symbol_data['EMA_26']
            symbol_data['Signal_Line'] = symbol_data['MACD'].ewm(span=9, adjust=False).mean()
            
            # Bollinger Bands
            symbol_data['Bollinger_Middle'] = symbol_data['Close'].rolling(window=20).mean()
            symbol_data['Bollinger_Std'] = symbol_data['Close'].rolling(window=20).std()
            symbol_data['Bollinger_Upper'] = symbol_data['Bollinger_Middle'] + (2 * symbol_data['Bollinger_Std'])
            symbol_data['Bollinger_Lower'] = symbol_data['Bollinger_Middle'] - (2 * symbol_data['Bollinger_Std'])
            
            # Volatility (20-day standard deviation)
            symbol_data['Volatility'] = symbol_data['Close'].rolling(window=20, min_periods=1).std()
            
            # Daily Returns
            symbol_data['Daily_Return'] = symbol_data['Close'].pct_change()
            
            # RSI (Relative Strength Index)
            symbol_data['RSI'] = calculate_rsi(symbol_data['Close'])
            
            # ATR (Average True Range)
            symbol_data['ATR'] = calculate_atr(symbol_data)
            
            # Update main dataframe
            df.loc[mask, indicators] = symbol_data[indicators].values
        
        logger.info(f"Technical indicators calculated for {df['Symbol'].nunique()} symbols")
        return df
        
    except Exception as e:
        logger.error(f"Error in technical indicators: {str(e)}")
        import traceback
        traceback.print_exc()
        return df

def calculate_rsi(prices, period=14):
    """Calculate Relative Strength Index"""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period, min_periods=1).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period, min_periods=1).mean()
    
    # Avoid division by zero
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def calculate_atr(df, period=14):
    """Calculate Average True Range"""
    high_low = df['High'] - df['Low']
    high_close = np.abs(df['High'] - df['Close'].shift())
    low_close = np.abs(df['Low'] - df['Close'].shift())
    
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    true_range = np.max(ranges, axis=1)
    atr = true_range.rolling(period, min_periods=1).mean()
    
    return atr

# ============================================================================
# SUMMARY GENERATION
# ============================================================================

def generate_update_summary(full_df, new_df, failed_symbols):
    """Generate detailed update summary"""
    print("\n" + "="*80)
    print("UPDATE SUMMARY - INDIAN IT STOCK DATA".center(80))
    print("="*80)
    
    current_time = get_indian_timezone_now()
    print(f"\nUpdate Time: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"Total Records: {len(full_df)}")
    print(f"Date Range: {full_df['Date'].min().strftime('%Y-%m-%d')} to {full_df['Date'].max().strftime('%Y-%m-%d')}")
    print(f"Companies Tracked: {full_df['Symbol'].nunique()}")
    
    if new_df is not None and len(new_df) > 0:
        print(f"\nNew Records Added: {len(new_df)}")
        print(f"New Data Range: {new_df['Date'].min().strftime('%Y-%m-%d')} to {new_df['Date'].max().strftime('%Y-%m-%d')}")
    else:
        print("\nNo new records added (data is up to date)")
    
    print("\n" + "-"*80)
    print(f"{'Company':<30} {'Symbol':<15} {'Records':<10} {'Latest Price':<15} {'Change %'}")
    print("-"*80)
    
    for symbol in sorted(full_df['Symbol'].unique()):
        symbol_data = full_df[full_df['Symbol'] == symbol].sort_values('Date')
        
        if len(symbol_data) == 0:
            continue
        
        latest = symbol_data.iloc[-1]
        company_name = INDIAN_IT_STOCKS.get(symbol, symbol)
        latest_close = latest['Close']
        
        # Calculate change
        if 'Daily_Return' in symbol_data.columns and pd.notna(latest['Daily_Return']):
            change = latest['Daily_Return'] * 100
        else:
            change = 0
        
        # Format company name
        if len(company_name) > 29:
            company_name = company_name[:26] + "..."
        
        change_str = f"{change:+.2f}%" if change != 0 else "N/A"
        
        print(f"{company_name:<30} {symbol:<15} {len(symbol_data):<10} INR {latest_close:>9.2f}   {change_str}")
    
    if failed_symbols:
        print("\n" + "-"*80)
        print(f"FAILED UPDATES: {', '.join(failed_symbols)}")
    
    # Technical indicators summary
    print("\n" + "-"*80)
    print("TECHNICAL INDICATORS STATUS:")
    
    for symbol in sorted(full_df['Symbol'].unique()):
        symbol_data = full_df[full_df['Symbol'] == symbol].sort_values('Date').tail(1)
        
        if len(symbol_data) == 0:
            continue
        
        latest = symbol_data.iloc[0]
        rsi = latest.get('RSI', np.nan)
        ma_20 = latest.get('MA_20', np.nan)
        
        company_name = INDIAN_IT_STOCKS.get(symbol, symbol)[:20]
        
        rsi_str = f"{rsi:.2f}" if pd.notna(rsi) else "N/A"
        ma_str = f"INR {ma_20:.2f}" if pd.notna(ma_20) else "N/A"
        
        print(f"{company_name:<20} | RSI: {rsi_str:<8} | MA(20): {ma_str}")
    
    print("="*80 + "\n")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("INDIAN IT STOCK PREDICTION - DATA UPDATE SYSTEM".center(80))
    print("="*80 + "\n")
    
    start_time = get_indian_timezone_now()
    logger.info(f"Process started: {start_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    
    success = update_stock_data_daily()
    
    end_time = get_indian_timezone_now()
    duration = (end_time - start_time).total_seconds()
    
    if success:
        logger.info(f"SUCCESS: Update completed in {duration:.2f} seconds")
        print(f"\n[SUCCESS] Data update completed successfully!")
        print(f"Duration: {duration:.2f} seconds")
    else:
        logger.error("FAILED: Update process encountered errors")
        print(f"\n[FAILED] Data update failed. Check logs for details.")
    
    logger.info(f"Process ended: {end_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
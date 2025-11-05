"""
Generate daily insights from updated stock data
Can be run standalone or integrated with scheduler
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
from pathlib import Path
import logging
import io

# Fix Windows console encoding
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add app to path
sys.path.append(str(Path(__file__).parent))

from app.config import (
    HISTORICAL_DATA_FILE, INDIAN_IT_STOCKS, 
    SYMBOLS, LOG_FILE, TIMEZONE
)
from update_daily_data import get_indian_timezone_now

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8', errors='replace'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def generate_daily_insights():
    """Generate insights from latest stock data"""
    try:
        print("\n" + "="*80)
        print("DAILY INSIGHTS GENERATION".center(80))
        print("="*80)
        
        current_time = get_indian_timezone_now()
        logger.info(f"Insights generation started at: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        # Load data
        if not HISTORICAL_DATA_FILE.exists():
            logger.error("No data file found. Run update_daily_data.py first.")
            return False
        
        df = pd.read_csv(HISTORICAL_DATA_FILE)
        df['Date'] = pd.to_datetime(df['Date'])
        
        logger.info(f"Loaded {len(df)} records")
        
        # Generate insights for each stock
        insights = []
        
        for symbol in SYMBOLS:
            symbol_data = df[df['Symbol'] == symbol].sort_values('Date')
            
            if symbol_data.empty:
                continue
            
            company_name = INDIAN_IT_STOCKS[symbol]['name']
            latest = symbol_data.iloc[-1]
            
            # Calculate metrics
            insight = analyze_stock(symbol, company_name, symbol_data, latest)
            insights.append(insight)
        
        # Display insights
        display_insights(insights)
        
        # Save insights to file
        save_insights(insights)
        
        logger.info("Insights generation completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error generating insights: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def analyze_stock(symbol, company_name, historical_data, latest_data):
    """Analyze individual stock and generate insights"""
    
    # Get latest values
    current_price = latest_data['Close']
    
    # Calculate trend
    if len(historical_data) >= 5:
        ma_5 = latest_data.get('MA_5', current_price)
        ma_20 = latest_data.get('MA_20', current_price)
        
        if current_price > ma_5 > ma_20:
            trend = "STRONG UPTREND"
        elif current_price > ma_20:
            trend = "UPTREND"
        elif current_price < ma_5 < ma_20:
            trend = "STRONG DOWNTREND"
        elif current_price < ma_20:
            trend = "DOWNTREND"
        else:
            trend = "SIDEWAYS"
    else:
        trend = "INSUFFICIENT DATA"
    
    # RSI Analysis
    rsi = latest_data.get('RSI', 50)
    if pd.notna(rsi):
        if rsi > 70:
            rsi_signal = "OVERBOUGHT"
        elif rsi < 30:
            rsi_signal = "OVERSOLD"
        else:
            rsi_signal = "NEUTRAL"
    else:
        rsi_signal = "N/A"
    
    # Volatility
    volatility = latest_data.get('Volatility', 0)
    if pd.notna(volatility):
        if volatility > historical_data['Volatility'].mean() * 1.5:
            volatility_signal = "HIGH"
        elif volatility < historical_data['Volatility'].mean() * 0.5:
            volatility_signal = "LOW"
        else:
            volatility_signal = "NORMAL"
    else:
        volatility_signal = "N/A"
    
    # Volume Analysis
    avg_volume = historical_data['Volume'].tail(20).mean()
    current_volume = latest_data['Volume']
    
    if current_volume > avg_volume * 1.5:
        volume_signal = "HIGH VOLUME"
    elif current_volume < avg_volume * 0.5:
        volume_signal = "LOW VOLUME"
    else:
        volume_signal = "NORMAL VOLUME"
    
    # Daily change
    daily_return = latest_data.get('Daily_Return', 0)
    if pd.notna(daily_return):
        daily_change_pct = daily_return * 100
    else:
        daily_change_pct = 0
    
    return {
        'symbol': symbol,
        'company': company_name,
        'price': current_price,
        'change': daily_change_pct,
        'trend': trend,
        'rsi': rsi,
        'rsi_signal': rsi_signal,
        'volatility_signal': volatility_signal,
        'volume_signal': volume_signal,
        'date': latest_data['Date']
    }

def display_insights(insights):
    """Display insights in formatted table"""
    print("\n" + "="*100)
    print("MARKET INSIGHTS - INDIAN IT STOCKS".center(100))
    print("="*100)
    
    print(f"\n{'Company':<25} {'Symbol':<12} {'Price':<12} {'Change %':<10} {'Trend':<15} {'RSI Signal':<12}")
    print("-"*100)
    
    for insight in insights:
        company = insight['company']
        if len(company) > 24:
            company = company[:21] + "..."
        
        print(f"{company:<25} "
              f"{insight['symbol']:<12} "
              f"INR {insight['price']:>7.2f}  "
              f"{insight['change']:>+7.2f}%  "
              f"{insight['trend']:<15} "
              f"{insight['rsi_signal']:<12}")
    
    print("="*100)
    
    # Summary
    print("\nSUMMARY:")
    uptrend = sum(1 for i in insights if 'UPTREND' in i['trend'])
    downtrend = sum(1 for i in insights if 'DOWNTREND' in i['trend'])
    
    print(f"Stocks in Uptrend: {uptrend}")
    print(f"Stocks in Downtrend: {downtrend}")
    print(f"Stocks Sideways: {len(insights) - uptrend - downtrend}")
    
    print("\n" + "="*100 + "\n")

def save_insights(insights):
    """Save insights to CSV file"""
    insights_df = pd.DataFrame(insights)
    
    current_time = get_indian_timezone_now()
    filename = Path(__file__).parent / 'data' / f'insights_{current_time.strftime("%Y%m%d")}.csv'
    
    insights_df.to_csv(filename, index=False)
    logger.info(f"Insights saved to: {filename}")

if __name__ == "__main__":
    print("\n" + "="*80)
    print("INDIAN IT STOCK PREDICTION - DAILY INSIGHTS".center(80))
    print("="*80 + "\n")
    
    success = generate_daily_insights()
    
    if success:
        print("\n[SUCCESS] Insights generated successfully!")
    else:
        print("\n[FAILED] Failed to generate insights!")
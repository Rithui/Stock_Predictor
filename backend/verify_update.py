"""
Verify that the update script is working
"""

import pandas as pd
from pathlib import Path
from datetime import datetime

DATA_FILE = Path('data/indian_it_sector_historical_data.csv')

print("="*60)
print("VERIFICATION - Stock Data Update")
print("="*60)

# Check if file exists
if not DATA_FILE.exists():
    print(f"\n[ERROR] Data file not found: {DATA_FILE}")
    print("Run update_daily_data.py first!")
    exit(1)

# Load data
df = pd.read_csv(DATA_FILE)
df['Date'] = pd.to_datetime(df['Date'])

print(f"\nFile: {DATA_FILE}")
print(f"File size: {DATA_FILE.stat().st_size / 1024:.2f} KB")
print(f"Last modified: {datetime.fromtimestamp(DATA_FILE.stat().st_mtime)}")

print(f"\nTotal records: {len(df)}")
print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
print(f"Companies: {df['Symbol'].nunique()}")

print("\nLatest data per company:")
print("-"*60)

for symbol in sorted(df['Symbol'].unique()):
    symbol_data = df[df['Symbol'] == symbol].sort_values('Date')
    latest = symbol_data.iloc[-1]
    print(f"{symbol:<15} Latest: {latest['Date'].date()}  "
          f"Close: INR {latest['Close']:.2f}  "
          f"Records: {len(symbol_data)}")

print("="*60)
print("\n[SUCCESS] Data file is valid!")
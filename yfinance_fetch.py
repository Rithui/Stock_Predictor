import yfinance as yf
import pandas as pd

# List of Indian IT sector stock symbols listed on NSE (Yahoo Finance uses .NS suffix)
it_stocks = ['TCS.NS', 'INFY.NS', 'WIPRO.NS', 'HCLTECH.NS', 'TECHM.NS']

# Define start and end dates for historical data
start_date = '2022-01-01'
end_date = '2025-10-10'  # Use current or desired end date

# Initialize empty dataframe to collect all stock data
all_stock_data = pd.DataFrame()

# Fetch historical data for each stock symbol
for symbol in it_stocks:
    print(f"Downloading data for {symbol}...")
    ticker = yf.Ticker(symbol)
    hist = ticker.history(start=start_date, end=end_date)
    hist['Symbol'] = symbol  # add symbol column for identification
    all_stock_data = pd.concat([all_stock_data, hist])

# Reset index to have date as a column instead of index
all_stock_data.reset_index(inplace=True)

# Save consolidated historical data to CSV file
all_stock_data.to_csv('indian_it_sector_historical_data.csv', index=False)
print("Data saved to indian_it_sector_historical_data.csv")

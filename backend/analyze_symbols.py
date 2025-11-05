import pandas as pd

print("Analyzing symbols in your CSV...\n")

df = pd.read_csv('data/indian_it_sector_historical_data.csv')

print("Unique symbols found:")
print("="*60)

for symbol in sorted(df['Symbol'].unique()):
    count = len(df[df['Symbol'] == symbol])
    base_symbol = symbol.replace('.NS', '').replace('.BO', '')
    
    # Get date range
    symbol_data = df[df['Symbol'] == symbol]
    date_range = f"{symbol_data['Date'].min()} to {symbol_data['Date'].max()}"
    
    print(f"Symbol: {symbol}")
    print(f"  Base: {base_symbol}")
    print(f"  Rows: {count}")
    print(f"  Dates: {date_range}")
    print()

print("="*60)
print("\nSuggested mapping for transform_csv.py:")
print("SYMBOL_TO_COMPANY = {")

for symbol in sorted(df['Symbol'].unique()):
    base = symbol.replace('.NS', '').replace('.BO', '')
    # Try to suggest a name
    suggestions = {
        'TCS': 'TCS',
        'INFY': 'Infosys',
        'WIPRO': 'Wipro',
        'HCLTECH': 'HCL Technologies',
        'TECHM': 'Tech Mahindra',
    }
    suggested_name = suggestions.get(base, base)
    print(f"    '{base}': '{suggested_name}',")

print("}")
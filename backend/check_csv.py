import pandas as pd
import os

csv_path = 'data/indian_it_sector_historical_data.csv'

print("Checking CSV file...\n")

# Check if file exists
if not os.path.exists(csv_path):
    print(f"❌ File not found: {csv_path}")
    print(f"   Current directory: {os.getcwd()}")
    print(f"   Please make sure the CSV file is in the 'data' folder")
else:
    print(f"✅ File exists: {csv_path}\n")
    
    # Read the file
    try:
        df = pd.read_csv(csv_path, nrows=5)
        
        print("Column names in your CSV:")
        print("="*50)
        for i, col in enumerate(df.columns, 1):
            print(f"{i}. '{col}'")
        
        print("\n" + "="*50)
        print("First few rows:")
        print(df.head())
        
        print("\n" + "="*50)
        print("Data shape:", df.shape)
        
        # Check for Company column variations
        company_cols = [col for col in df.columns if 'company' in col.lower()]
        if company_cols:
            print(f"\n✅ Found company-related columns: {company_cols}")
        else:
            print("\n❌ No 'Company' column found!")
            print("   Your CSV needs a 'Company' column with company names")
            
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")